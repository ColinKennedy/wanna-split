"""Copy or link packages with and without a namespace, and one that is missing.

The defaults come from ``linker`` when the file loads. That happens once for
each function that has them, so those calls are not part of the comparison.
"""

import posixpath
import types
import typing


class _Item(typing.NamedTuple):
    """A Python package and the namespace that it shares with others."""

    namespace_parts: tuple[str, ...]
    relative_path: str


class _Scenario(typing.NamedTuple):
    """What to build and which kinds of path to link instead of copy."""

    items: tuple[_Item, ...] = ()
    symlink: bool = False
    symlink_folders: bool = False
    symlink_files: bool = False
    failure: str = ""


_PLAIN = _Item((), "python")
_NESTED = _Item(("company", "team"), "python")
_SHARED = _Item(("company",), "shared")
_FILE = _Item(("company",), "module.py")
_MISSING = _Item(("company",), "missing")
_ALL = (_PLAIN, _NESTED, _SHARED, _FILE)
SCENARIOS = (
    _Scenario(),
    _Scenario(_ALL),
    _Scenario(_ALL, symlink=True),
    _Scenario(_ALL, symlink_folders=True),
    _Scenario(_ALL, symlink_files=True),
    _Scenario((_PLAIN, _MISSING, _FILE)),
    _Scenario((_NESTED,), failure="makedirs"),
    _Scenario((_PLAIN,), symlink=True, failure="symlink"),
    _Scenario((_FILE, _PLAIN), failure="copy"),
)


def _is_disabled():
    """Stand in for an environment variable that nobody set."""
    return False


def prepare(events, scenario):
    """Know the sources and one shared namespace that is already in place."""
    folders = ("/source/python", "/source/shared", "/build/shared/company")
    files = ("/source/module.py",)
    events.exists.side_effect = (*folders, *files).__contains__
    events.isdir.side_effect = folders.__contains__
    events.isfile.side_effect = files.__contains__
    if scenario.failure:
        getattr(events, scenario.failure).side_effect = OSError(scenario.failure)
    path = types.SimpleNamespace(
        exists=events.exists,
        isdir=events.isdir,
        isfile=events.isfile,
        join=posixpath.join,
    )
    arguments = (
        "/source",
        "/build",
        scenario.items,
        scenario.symlink,
        scenario.symlink_folders,
        scenario.symlink_files,
    )
    return arguments, {
        "_LOGGER": events.logger,
        "_copy_file_or_folder": events.copy,
        "_make_shared_python_init": events.make_shared_python_init,
        "linker": types.SimpleNamespace(
            must_symlink=_is_disabled,
            must_symlink_files=_is_disabled,
            must_symlink_folders=_is_disabled,
        ),
        "namespacer": types.SimpleNamespace(PythonPackageItem=_Item),
        "os": types.SimpleNamespace(
            makedirs=events.makedirs, path=path, symlink=events.symlink
        ),
        "remove": events.remove,
        "typing": typing,
    }
