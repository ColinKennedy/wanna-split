"""Look up cached, missing, unfinished and disappearing package payloads."""

import collections.abc
import contextlib
import errno
import json
import posixpath
import types
import typing

_FOLDER = "/cache/foo/1.0.0/af8d"
_NOW = 100.0


class _Status:
    """Record each comparison. Every status but one leads to the same result."""

    def __init__(self, events, name):
        self._events = events
        self.name = name

    def __ne__(self, other):
        self._events.compare(self.name, other.name)
        return self.name != other.name


class _Scenario(typing.NamedTuple):
    """The files of one hash folder.

    ``payloads`` maps the name of each file to its text, or to the error of
    opening it. ``copying`` maps the name of a payload to the time its copy
    began, or to the error of asking for that time.
    """

    payloads: collections.abc.Mapping | None = None
    copying: collections.abc.Mapping = types.MappingProxyType({})
    touch: Exception | None = None


_GONE = FileNotFoundError(errno.ENOENT, "gone")
_DENIED = PermissionError(errno.EACCES, "denied")
_MATCH = json.dumps({"handle": {"name": "foo"}})
_OTHER = json.dumps({"handle": {"name": "bar"}})

SCENARIOS = (
    _Scenario(),
    _Scenario({}),
    _Scenario({"a": "", "a.json": _MATCH}),
    _Scenario({"a.json": _OTHER, "b.json": "{}", "c.json": _MATCH, "d.json": _MATCH}),
    _Scenario({"a.json": _OTHER}),
    _Scenario({"a.json": _GONE, "b.json": _MATCH}),
    _Scenario({"a.json": _GONE}),
    _Scenario({"a.json": _DENIED, "b.json": _MATCH}),
    _Scenario({"a.json": "{"}),
    _Scenario({"a.json": _MATCH}, touch=_GONE),
    _Scenario({"a.json": _MATCH}, touch=_DENIED),
    _Scenario({"a.json": _MATCH, "b.json": _MATCH}, copying={"a": _NOW - 1}),
    _Scenario({"a.json": _MATCH, "b.json": _MATCH}, copying={"a": _NOW - 60}),
    _Scenario({"a.json": _MATCH, "b.json": _MATCH}, copying={"a": _GONE}),
)


def prepare(events, scenario):
    """Serve the folder from memory and keep the clock still."""
    payloads = scenario.payloads or {}
    copying = {
        posixpath.join(_FOLDER, f".copying-{name}"): began
        for name, began in scenario.copying.items()
    }
    existing = frozenset(copying) | (
        frozenset() if scenario.payloads is None else {_FOLDER}
    )

    def stat(path):
        if isinstance(copying[path], Exception):
            raise copying[path]
        return types.SimpleNamespace(st_mtime=copying[path])

    @contextlib.contextmanager
    def open_file(path):
        events.open(path)
        text = payloads[posixpath.basename(path)]
        if isinstance(text, Exception):
            raise text
        try:
            yield types.SimpleNamespace(read=lambda: text)
        finally:
            events.close(path)

    events.exists.side_effect = existing.__contains__
    events.get_hash_path.return_value = _FOLDER
    events.listdir.return_value = tuple(payloads)
    events.stat.side_effect = stat
    events.utime.side_effect = scenario.touch
    handle = types.SimpleNamespace(to_dict=lambda: {"name": "foo"})
    return (types.SimpleNamespace(handle=handle),), {
        "Variant": object,
        "errno": errno,
        "json": json,
        "open": open_file,
        "os": types.SimpleNamespace(
            listdir=events.listdir,
            path=types.SimpleNamespace(
                exists=events.exists,
                join=posixpath.join,
                splitext=posixpath.splitext,
            ),
            stat=events.stat,
            utime=events.utime,
        ),
        "time": types.SimpleNamespace(time=lambda: _NOW),
        "self": {
            "VARIANT_COPYING": _Status(events, "copying"),
            "VARIANT_COPY_STALLED": _Status(events, "stalled"),
            "VARIANT_FOUND": _Status(events, "found"),
            "VARIANT_NOT_FOUND": _Status(events, "missing"),
            "_COPYING_TIME_MAX": 5.0,
            "_get_hash_path": events.get_hash_path,
        },
    }
