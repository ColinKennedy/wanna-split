"""Read help from a given folder and from the caller's, with every kind of filter.

Two checks in the original guard the same thing: a caller without a package is
refused before ``get_data`` tests the package again. Only a package that is true
once and false afterwards gets to the last error, so one scenario has such a fake.
"""

import fnmatch
import functools
import posixpath
import types
import typing
from unittest import mock


class _Scenario(typing.NamedTuple):
    """The arguments of ``get_data`` and the folder that calls it."""

    directory: str = ""
    matches: object = ""
    resolve: bool = True
    excludes: frozenset[str] = frozenset()
    caller: str = "/packages/several"


_FOLDERS = (
    "/packages/empty",
    "/packages/flickering",
    "/packages/one",
    "/packages/several",
    "/unrelated",
)
_HELP = types.MappingProxyType(
    {
        "/packages/empty": None,
        "/packages/one": "README.md",
        "/packages/several": (
            ("Home Page", "https://example.com"),
            ("API Documentation", "docs/index.html"),
            ("api notes", "docs/missing.html"),
        ),
    }
)
SCENARIOS = (
    _Scenario(),
    _Scenario(resolve=False, excludes=frozenset(("/packages/one",))),
    _Scenario("/packages/several", "API"),
    _Scenario("/packages/several", "*o*e*"),
    _Scenario("/packages/several", str.istitle),
    _Scenario("/packages/one"),
    _Scenario("/packages/one", "Home"),
    _Scenario("/packages/empty"),
    _Scenario("/unrelated"),
    _Scenario("/missing"),
    _Scenario(caller="/missing"),
    _Scenario(caller="/unrelated"),
    _Scenario(caller="/packages/flickering"),
)


def prepare(events, scenario):
    """Know a few folders, of which some hold a package and one has a page."""
    events.flickering = mock.MagicMock()
    events.flickering.__bool__.side_effect = (True, False)
    packages = {
        folder: types.SimpleNamespace(filepath=f"{folder}/package.py", help=help_)
        for folder, help_ in _HELP.items()
    }
    packages["/packages/flickering"] = events.flickering
    events.finder.get_nearest_rez_package.side_effect = packages.get
    events.discover_external_directory.return_value = scenario.caller
    events.isdir.side_effect = _FOLDERS.__contains__
    events.exists.side_effect = lambda path: path.endswith(("index.html", ".md"))
    path = types.SimpleNamespace(
        dirname=posixpath.dirname,
        exists=events.exists,
        isdir=events.isdir,
        join=posixpath.join,
        normcase=posixpath.normcase,
    )
    arguments = (
        scenario.directory,
        scenario.matches,
        scenario.resolve,
        scenario.excludes,
    )
    return arguments, {
        "_LOGGER": events.logger,
        "_discover_external_directory": events.discover_external_directory,
        "finder": events.finder,
        "fnmatch": fnmatch,
        "functools": functools,
        "os": types.SimpleNamespace(path=path),
        "rez_configuration": types.SimpleNamespace(DEFAULT_HELP_LABEL="Home Page"),
        "six": types.SimpleNamespace(string_types=(str,)),
    }
