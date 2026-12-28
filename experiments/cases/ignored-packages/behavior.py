"""Sort packages into ignored, skipped and remaining ones, with patterns from files."""

import argparse
import fnmatch
import io
import operator
import posixpath
import types
import typing

_FILES = types.MappingProxyType({"/lists/ignored.txt": "legacy_*\nfoo\n"})


class _Package(typing.NamedTuple):
    """The only attribute of a Rez package that matters here."""

    name: str


class _Scenario(typing.NamedTuple):
    """What the user asked for. The search fails if ``found`` is ``None``."""

    ignore_patterns: tuple[str, ...] = ()
    packages_path: str | tuple[str, ...] = ()
    search_packages_path: str | tuple[str, ...] = ()
    rez_packages: tuple[str, ...] = ()
    found: tuple[str, ...] | None = ("foo", "bar", "legacy_tool")


SCENARIOS = (
    _Scenario(found=()),
    _Scenario(),
    _Scenario(ignore_patterns=("leg*", "ba?"), packages_path=("/packages",)),
    _Scenario(
        ignore_patterns=("/lists/ignored.txt",),
        packages_path="/packages:/more",
        search_packages_path="/extra",
    ),
    _Scenario(ignore_patterns=("/lists/missing.txt", "*o*")),
    _Scenario(ignore_patterns=("*",), rez_packages=("bar",)),
    _Scenario(rez_packages=("foo", "legacy_tool")),
    _Scenario(found=None),
)


def _open(path, _):
    """Open one of the pattern files, or fail like the real function."""
    if path not in _FILES:
        raise OSError(path)
    return io.StringIO(_FILES[path])


def prepare(events, scenario):
    """Start every run with its own lists, because the skipped packages grow."""
    if scenario.found is None:
        events.find_packages.side_effect = RuntimeError("no such repository")
    else:
        events.find_packages.return_value = (
            [_Package(name) for name in scenario.found],
            [_Package("invalid")],
            [_Package("skipped")],
        )
    events.registry.get_package_finder.return_value = events.find_packages
    events.isfile.side_effect = _FILES.__contains__
    events.open.side_effect = _open
    arguments = argparse.Namespace(
        command="run",
        ignore_patterns=scenario.ignore_patterns,
        packages_path=scenario.packages_path,
        search_packages_path=scenario.search_packages_path,
        rez_packages=scenario.rez_packages,
    )
    if not isinstance(scenario.packages_path, str):
        arguments.packages_path = list(scenario.packages_path)
    if not isinstance(scenario.search_packages_path, str):
        arguments.search_packages_path = list(scenario.search_packages_path)
    return (arguments,), {
        "fnmatch": fnmatch,
        "open": events.open,
        "operator": operator,
        "os": types.SimpleNamespace(
            pathsep=":",
            path=types.SimpleNamespace(isabs=posixpath.isabs, isfile=events.isfile),
        ),
        "registry": events.registry,
        "six": types.SimpleNamespace(string_types=(str,)),
    }
