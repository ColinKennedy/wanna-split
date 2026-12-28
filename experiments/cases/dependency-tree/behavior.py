"""Collect the dependencies of resolved, build-only and missing packages."""

import collections.abc
import types
import typing


class NoPackage(Exception):
    """A request without any package."""


class Request(typing.NamedTuple):
    """The parts of a package request which decide if it is followed."""

    name: str
    range: str = "1+"
    ephemeral: bool = False
    conflict: bool = False


class _Scenario(typing.NamedTuple):
    """The requests of each package, by where the package can be found."""

    resolved: collections.abc.Mapping = types.MappingProxyType({})
    installed: collections.abc.Mapping = types.MappingProxyType({})
    error: Exception | None = None


_IGNORED = (
    Request(".feature", ephemeral=True),
    Request("excluded", conflict=True),
)

SCENARIOS = (
    _Scenario(resolved={"root": ()}),
    _Scenario(resolved={"root": _IGNORED}),
    _Scenario(
        resolved={
            "root": (*_IGNORED, Request("left"), Request("right")),
            "left": (Request("shared", "2"),),
            "right": (Request("shared", "2"), Request("tool")),
            "shared": (),
        },
        installed={"tool": (Request("shared"),)},
    ),
    _Scenario(installed={"root": ()}),
    _Scenario(),
    _Scenario(resolved={"root": (Request("tool"),)}, installed={"other": ()}),
    _Scenario(resolved={"root": (Request("tool"),)}, error=OSError("unreachable")),
)


def prepare(events, scenario):
    """Let a package be the pair of its name and its requests."""

    def find_resolved(name):
        requests = scenario.resolved.get(name)
        return None if requests is None else (name, requests)

    def iterate_installed(name, range_, paths):
        if scenario.error:
            raise scenario.error
        return iter(
            (name, requests)
            for found, requests in scenario.installed.items()
            if found == name
        )

    events.get_resolved_package.side_effect = find_resolved
    events.iter_packages.side_effect = iterate_installed
    events.query.side_effect = lambda package: package[1]
    context = types.SimpleNamespace(
        get_resolved_package=events.get_resolved_package, package_paths=("/packages",)
    )
    return (events.query, Request("root"), context), {
        "exception": types.SimpleNamespace(NoPackage=NoPackage),
        "packages": types.SimpleNamespace(iter_packages=events.iter_packages),
    }
