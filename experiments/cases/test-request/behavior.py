"""Request packages with and without tests, and tests with and without requirements.

``collections.Mapping`` left Python in 3.10, so a stand-in still has it.
"""

import collections.abc
import types
import typing
from unittest import mock


class _MissingTests(Exception):
    """Stands in for the error about tests that the package lacks."""


class _NoValidPackageFound(Exception):
    """Stands in for the error about a request that matches nothing."""


class _Scenario(typing.NamedTuple):
    """One command line."""

    request: str
    tests: tuple[str, ...] = ()
    shell: str = ""


_TESTS = types.MappingProxyType(
    {
        "docs": types.MappingProxyType({"command": "sphinx", "requires": None}),
        "lint": "pylint tool",
        "style": types.MappingProxyType({"command": "black"}),
        "unit": types.MappingProxyType(
            {"command": "pytest", "requires": ("mock-3", 7)}
        ),
    }
)
_PACKAGES = types.MappingProxyType(
    {
        "tool-1": types.SimpleNamespace(name="tool", tests=_TESTS),
        "untested": types.SimpleNamespace(name="untested", tests=None),
    }
)
SCENARIOS = (
    _Scenario("unknown"),
    _Scenario("untested"),
    _Scenario("untested", ("unit",)),
    _Scenario("tool-1"),
    _Scenario("tool-1", ("docs", "lint", "style")),
    _Scenario("tool-1", ("unit", "lint"), "bash"),
    _Scenario("tool-1", ("unit",), "broken"),
)


def _find_tests(names, package_tests):
    """Accept exact names only and refuse the ones that the package lacks."""
    missing = sorted(set(names) - set(package_tests))
    if missing:
        raise _MissingTests(missing)
    return names


def prepare(events, scenario):
    """Look up a package by its request and fail to start one of the shells."""
    events.packages.get_latest_package_from_string.side_effect = _PACKAGES.get
    events.get_test_names.side_effect = _find_tests
    events.patch_main = mock.MagicMock()
    if scenario.shell == "broken":
        events.main.run.side_effect = RuntimeError("no such shell")
    return tuple(scenario), {
        "_LOGGER": events.logger,
        "_get_test_names": events.get_test_names,
        "_main": events.main,
        "_patch_main": events.patch_main,
        "collections": types.SimpleNamespace(Mapping=collections.abc.Mapping),
        "exceptions": types.SimpleNamespace(NoValidPackageFound=_NoValidPackageFound),
        "packages": events.packages,
    }
