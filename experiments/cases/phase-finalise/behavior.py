"""Finalise solved phases with ordered, conflicting, cyclic and unknown packages."""

import dataclasses
import types
import typing


class _Requirement(typing.NamedTuple):
    """A package that some variant needs, or refuses to run with."""

    name: str
    conflict: bool = False


@dataclasses.dataclass(frozen=True)
class _Scope:
    """One package family of the resolve. ``requires`` is ``None`` if unsolved."""

    package_name: str
    requires: tuple[_Requirement, ...] | None = ()
    is_conflict: bool = False

    def _get_solved_variant(self):
        if self.requires is None:
            return None
        return types.SimpleNamespace(
            version="1.0",
            requires_list=types.SimpleNamespace(requirements=self.requires),
        )


class _Graph:
    """The part of ``pygraph``'s ``digraph`` that finalising needs."""

    def __init__(self):
        self._nodes = []
        self.edges = []

    def add_nodes(self, nodes):
        """Add package names."""
        self._nodes.extend(nodes)

    def add_edge(self, edge):
        """Add one dependency, from a package to what it needs."""
        self.edges.append(edge)

    def nodes(self):
        """List every package name."""
        return self._nodes

    def __repr__(self):
        return f"_Graph({sorted(self._nodes)}, {sorted(self.edges)})"


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """A phase. ``solved`` is what ``_is_solved`` answers, one call at a time."""

    scopes: tuple[_Scope, ...] = ()
    requests: tuple[str, ...] = ()
    cycle: tuple[str, ...] = ()
    solved: tuple[bool, ...] = (True, True)


_MAYA = _Scope("maya", (_Requirement("python"), _Requirement("houdini", conflict=True)))
_PLUGIN = _Scope("plugin", (_Requirement("maya"), _Requirement("six")))
_PYTHON = _Scope("python")
_SIX = _Scope("six", (_Requirement("python"),))

SCENARIOS = (
    _Scenario(),
    _Scenario((_PLUGIN, _MAYA, _PYTHON, _SIX), ("plugin", "maya")),
    _Scenario((_PYTHON, _SIX, _MAYA, _PLUGIN), ("python", "python", "plugin")),
    _Scenario((_PYTHON, _Scope("houdini", is_conflict=True)), ("houdini", "python")),
    _Scenario((_Scope(".feature", requires=None), _PYTHON), (".feature", "python")),
    _Scenario((_PLUGIN, _MAYA, _PYTHON, _SIX), ("plugin",), cycle=("maya", "plugin")),
    _Scenario((_PYTHON,), ("python",), solved=(False,)),
    # Two answers that disagree are the only way to finalise without a graph.
    _Scenario((_PYTHON,), ("python",), solved=(True, False)),
    _Scenario((_PYTHON,), ("python",), cycle=("python",), solved=(True, False)),
)


def _accessibility(graph):
    """Map each package to itself and everything below it."""
    reachable = {}
    for node in graph.nodes():
        found = [node]
        for parent in found:
            found.extend(
                child
                for source, child in graph.edges
                if source == parent and child not in found
            )
        reachable[node] = found
    return reachable


def _copy(phase):
    """Copy into something that prints its attributes, to compare the result."""
    return types.SimpleNamespace(**vars(phase))


def prepare(events, scenario):
    """Use real graph searches, except for the cycle that the scenario picks."""
    events.is_solved.side_effect = scenario.solved
    events.find_cycle.return_value = scenario.cycle
    requests = tuple(types.SimpleNamespace(name=name) for name in scenario.requests)
    return (), {
        "self": {
            "_is_solved": events.is_solved,
            "scopes": scenario.scopes,
            "solver": types.SimpleNamespace(request_list=requests),
        },
        "Cycle": tuple,
        "SolverStatus": types.SimpleNamespace(cyclic="cyclic"),
        "T": str,
        "VersionedObject": types.SimpleNamespace(construct="{}-{}".format),
        "_Common": object,
        "_ResolvePhase": object,
        "accessibility": _accessibility,
        "copy": types.SimpleNamespace(copy=_copy),
        "digraph": _Graph,
        "find_cycle": events.find_cycle,
    }
