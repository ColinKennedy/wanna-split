"""Look for the caller's directory, on disk first and then among the installed eggs."""

import posixpath
import types
import typing

_DIRECTORY_SEPARATOR = "/"


class _Scenario(typing.NamedTuple):
    """The file that called, and the search path of the interpreter."""

    file_path: str
    is_on_disk: bool = False
    search_paths: tuple[str, ...] = (
        "/usr/lib/python",
        "/packages/bar/2.0.0/python",
        "/packages/foo/1.0.0/python/foo.egg",
    )


SCENARIOS = (
    _Scenario(""),
    _Scenario("/work/foo/python/foo.py", is_on_disk=True),
    _Scenario("build/foo/1.0.0/namespace/file.py"),
    _Scenario("build/python/bar/2.0.0/file.py"),
    _Scenario("eggs/foo/1.0.0/file.py"),
    _Scenario("build/foo/9.9.9/file.py"),
    _Scenario("build"),
    _Scenario("build/foo/1.0.0/file.py", search_paths=()),
    _Scenario(_DIRECTORY_SEPARATOR),
)


def _split(path):
    """List the folders of a path, without the root."""
    return [part for part in path.split(_DIRECTORY_SEPARATOR) if part]


def _make_chains(sequence):
    """Pair each item with the next one."""
    return [sequence[index : index + 2] for index in range(len(sequence) - 1)]


def _iter_sub_finder(smaller, larger):
    """Yield every index at which ``larger`` contains ``smaller``."""
    for index in range(len(larger)):
        if larger[index : index + len(smaller)] == smaller:
            yield index


def prepare(events, scenario):
    """Name the calling file and decide whether its directory exists."""
    events.get_first_external_path.return_value = scenario.file_path
    events.isdir.return_value = scenario.is_on_disk
    events.split_os_path_asunder.side_effect = _split
    events.iter_sub_finder.side_effect = _iter_sub_finder
    return (frozenset(("/packages/rez_utilities",)),), {
        "_get_first_external_path": events.get_first_external_path,
        "iterbot": types.SimpleNamespace(
            iter_sub_finder=events.iter_sub_finder, make_chains=_make_chains
        ),
        "os": types.SimpleNamespace(
            path=types.SimpleNamespace(dirname=posixpath.dirname, isdir=events.isdir)
        ),
        "pathrip": types.SimpleNamespace(
            split_os_path_asunder=events.split_os_path_asunder
        ),
        "sys": types.SimpleNamespace(path=list(scenario.search_paths)),
    }
