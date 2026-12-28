"""Refuse bad input, then write a version over an old one or where none was."""

import copy
import posixpath
import types
import typing
from unittest import mock


class _Scenario(typing.NamedTuple):
    """The arguments of ``bump`` and the package that it finds."""

    minor: int = 0
    absolute: bool = False
    normalize: bool = False
    version: str | None = "1.2.3"
    prefixes: tuple[str, ...] = ()
    failure: str = ""


# ``_bump_version`` only ever asks its nested ``_bump`` for the minor position.
UNREACHABLE = ("raise NotImplementedError('Need to support non-minor bumps.')",)
SCENARIOS = (
    _Scenario(),
    _Scenario(-1, absolute=True),
    _Scenario(1, version=None),
    _Scenario(1),
    _Scenario(0, absolute=True, normalize=True, prefixes=("\n",)),
    _Scenario(4, absolute=True, normalize=True, prefixes=("\n",)),
    _Scenario(-2, normalize=True, prefixes=("", "\n    ")),
    _Scenario(1, failure="bump"),
    _Scenario(1, failure="read"),
    _Scenario(1, failure="parse"),
    _Scenario(1, prefixes=(" ",), failure="write"),
)


def prepare(events, scenario):
    """Find one ``version`` assignment for each prefix and fail where asked to."""
    version = None
    if scenario.version:
        tokens = scenario.version.split(".")
        minor = "beta" if scenario.failure == "bump" else tokens[1]
        version = types.SimpleNamespace(minor=minor, tokens=tokens, _str="cached")
    events.parso_utility.find_assignment_nodes.return_value = [
        types.SimpleNamespace(children=(types.SimpleNamespace(prefix=prefix),))
        for prefix in scenario.prefixes
    ]
    events.convention.insert_or_append.return_value.get_code.return_value = "changed"
    events.open = mock.MagicMock()
    reader = events.open.return_value.__enter__.return_value
    reader.read.return_value = 'name = "tool"'
    events.make_path_writable = mock.MagicMock()
    events.open_file_for_write = mock.MagicMock()
    steps = {
        "read": events.open,
        "parse": events.parso.parse,
        "write": events.open_file_for_write,
    }
    if scenario.failure in steps:
        steps[scenario.failure].side_effect = OSError(scenario.failure)
    package = types.SimpleNamespace(
        filepath="/packages/tool/1.2.3/package.py", version=version
    )
    return (package, scenario.minor, scenario.absolute, scenario.normalize), {
        "convention": events.convention,
        "copy": copy,
        "filesystem": types.SimpleNamespace(
            make_path_writable=events.make_path_writable
        ),
        "open": events.open,
        "os": types.SimpleNamespace(path=posixpath),
        "parso": events.parso,
        "parso_utility": events.parso_utility,
        "serialise": types.SimpleNamespace(
            open_file_for_write=events.open_file_for_write
        ),
        "tree": events.tree,
        "version_": types.SimpleNamespace(NumericToken=str),
    }
