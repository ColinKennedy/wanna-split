"""Collect dependencies of distributions that use every version operator."""

import dataclasses
import types


@dataclasses.dataclass(frozen=True)
class _Requirement:
    """What one distribution asks of another."""

    project_name: str
    specs: tuple[tuple[str, str], ...] = ()


@dataclasses.dataclass(frozen=True)
class _Distribution:
    """An installed distribution."""

    project_name: str
    requirements: tuple[_Requirement, ...] = ()

    def requires(self):
        """List the direct dependencies."""
        return self.requirements


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """The installed distributions. The first one is the one to look at."""

    installed: tuple[_Distribution, ...]
    recurse: bool = True


_CHAIN = (
    _Distribution("sphinx-theme", (_Requirement("sphinx", ((">=", "2"),)),)),
    _Distribution("sphinx", (_Requirement("docutils", (("==", "0.17"),)),)),
    _Distribution("docutils"),
)

SCENARIOS = (
    _Scenario((_Distribution("six"),)),
    _Scenario(_CHAIN),
    _Scenario(_CHAIN, recurse=False),
    _Scenario(
        (
            _Distribution("jinja2", (_Requirement("markup-safe"),)),
            _Distribution("markup-safe", (_Requirement("jinja2", (("<", "3"),)),)),
        )
    ),
    _Scenario(
        (
            _Distribution(
                "requests",
                (
                    _Requirement("urllib3", (("<=", "1.26"), (">", "1.21"))),
                    _Requirement("chardet", (("!=", "3.0"),)),
                    _Requirement("idna", (("~=", "2.5"), ("!=", "2.6"))),
                ),
            ),
            _Distribution("urllib3"),
            _Distribution("idna"),
        )
    ),
    # A dependency that is not installed.
    _Scenario((_Distribution("flask", (_Requirement("click"),)),)),
)


def _convert_name(name):
    return name.replace("-", "_")


def prepare(events, scenario):
    """Look distributions up by their Rez name, or by the distribution itself."""
    found = {_convert_name(item.project_name): item for item in scenario.installed}
    found.update((item, item) for item in scenario.installed)
    first = _convert_name(scenario.installed[0].project_name)
    events.from_name.side_effect = found.__getitem__
    return (first, scenario.recurse), {
        "convert_name": _convert_name,
        "convert_version": str,
        "importlib_metadata": types.SimpleNamespace(
            Distribution=types.SimpleNamespace(from_name=events.from_name)
        ),
        "print": events.print,
        "sys": types.SimpleNamespace(stderr="stderr"),
    }
