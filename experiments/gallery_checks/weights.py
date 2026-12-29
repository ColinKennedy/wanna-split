"""Compare reviewed minimal_branching edits using observable graph operations."""

import functools
from collections.abc import Iterable, Iterator
from types import CodeType, SimpleNamespace
from typing import NamedTuple, Protocol, cast

# test_rewrites reads these through whichever module a comparison names.
__all__ = ("all_cases", "observe")

_MISSING = object()


class _Case(NamedTuple):
    """Supply the inputs for a fresh call to the original or a rewrite."""

    label: str
    weights: tuple[object, ...]
    result: str = "distinct"
    nodes: int = 5
    attr: str = "weight"
    default: float = 1
    preserve_attrs: bool = False
    partition: str | None = None




class _Observation(NamedTuple):
    """Save ordered calls and state even on a partial failure."""

    events: tuple[tuple[object, ...], ...]
    outcome: tuple[str, ...]
    graphs: tuple[tuple[object, ...], ...]


class _Injected(RuntimeError):
    """Stop at a specific operation, before applying its effects."""


class _Branching(Protocol):
    def __call__(
        self,
        graph: object,
        *,
        attr: str = ...,
        default: float = ...,
        preserve_attrs: bool = ...,
        partition: str | None = ...,
    ) -> object: ...


@functools.cache
def all_cases() -> tuple[_Case, ...]:
    """The graphs that both rewrites must handle alike."""
    return (
        _Case("empty", (), nodes=0),
        _Case("isolates", ()),
        _Case("singleton", (0,), nodes=2),
        _Case("ties", (5, 5, 5)),
        _Case("missing", (_MISSING, _MISSING), default=-3),
        _Case("mixed", (-7, 0, 9, _MISSING)),
        _Case(
            "custom",
            (-2.5, _MISSING, 4.5),
            attr="cost",
            default=0.25,
            preserve_attrs=True,
            partition="gate",
        ),
        _Case("invalid", (2, None)),
        _Case("empty result", (5, -3), "empty"),
        # Stress the caller's assumptions about the collaborator.
        _Case("same graph", (-4, 2), "same"),
        _Case("shared attributes", (2, 7, -1), "shared"),
        _Case("modified input", (3, 6), "mutate"),
        _Case("missing result weight", (9, 1), "omit", default=4),
    )


def observe(program: CodeType, case: _Case, fail_at: int = 0) -> _Observation:
    """Trace one call from fresh state. Edge IDs expose shared attribute dictionaries."""
    events: list[tuple[object, ...]] = []

    def record(*event: object) -> None:
        events.append(event)

        if len(events) == fail_at:
            raise _Injected(fail_at)

    class Data(dict[str, object]):
        def __init__(self, key: object, values: dict[str, object]) -> None:
            super().__init__(values)
            self.key = key

        def get(self, key: str, default: object = None) -> object:
            record("get", self.key, key, default)

            return super().get(key, default)

        def __setitem__(self, key: str, value: object) -> None:
            record("set", self.key, key, value)
            super().__setitem__(key, value)

    class Edges:
        def __init__(self, name: str, rows: Iterable[Data]) -> None:
            self.name, self.rows = name, tuple(rows)

        def __bool__(self) -> bool:
            record("has edges", self.name)

            return bool(self.rows)

        def __call__(
            self, *, data: str | bool, default: object = None
        ) -> Iterator[tuple[int, int, object]]:
            record("edges", self.name, data, default)

            return self._iterate(data, default)

        def _iterate(
            self, data: str | bool, default: object
        ) -> Iterator[tuple[int, int, object]]:
            for index, row in enumerate(self.rows):
                record("visit", self.name, row.key)
                key = cast("str", data)

                yield index, index + 1, row if data is True else row.get(key, default)

    class Graph:
        def __init__(self, name: str, rows: Iterable[Data]) -> None:
            self.name, self.edges, self.clears = name, Edges(name, rows), 0
            graphs.append(self)

        def __len__(self) -> int:
            record("nodes", self.name)

            return case.nodes

        def copy(self) -> "Graph":
            record("copy", self.name)
            rows = (Data(("copy", i), d) for i, d in enumerate(self.edges.rows))

            return Graph("copy", rows)

        def state(self) -> tuple[object, ...]:
            rows = tuple((d.key, tuple(d.items())) for d in self.edges.rows)

            return self.name, self.clears, rows

    graphs: list[Graph] = []

    def clear(graph: Graph) -> None:
        record("clear", graph.state())
        graph.clears += 1

    def maximum(
        graph: Graph,
        attr: str,
        default: float,
        preserve_attrs: bool,
        partition: str | None,
    ) -> Graph:
        """Expose transformed inputs and return the selected edges in reverse order."""
        record("maximum", graph.state(), attr, default, preserve_attrs, partition)

        if case.result == "same":
            return graph

        rows = graph.edges.rows[::-1]

        if case.result == "shared":
            return Graph("B", rows)

        if case.result == "mutate":
            rows[0][attr] = default + 11

        result = []

        for i, row in enumerate(rows if case.result != "empty" else ()):
            values = dict(row) if preserve_attrs else {attr: row[attr]}

            if case.result == "omit" and i == 0:
                values.pop(attr)

            result.append(Data(("B", i), values))

        return Graph("B", result)

    rows = []

    for i, weight in enumerate(case.weights):
        values: dict[str, object] = {"tag": i, "gate": "open"}

        if case.attr != "weight":
            values["weight"] = 100 + i

        if weight is not _MISSING:
            values[case.attr] = weight

        rows.append(Data(("G", i), values))

    graph = Graph("G", rows)
    env = {
        "__builtins__": {"len": len},
        "INF": float("inf"),
        "nx": SimpleNamespace(_clear_cache=clear),
        "maximum_branching": maximum,
    }
    exec(program, env)  # noqa: S102
    branch = cast(_Branching, env["minimal_branching"])

    try:
        if (case.attr, case.default, case.preserve_attrs, case.partition) == (
            "weight",
            1,
            False,
            None,
        ):
            result = branch(graph)
        else:
            result = branch(
                graph,
                attr=case.attr,
                default=case.default,
                preserve_attrs=case.preserve_attrs,
                partition=case.partition,
            )
    except (_Injected, TypeError) as error:
        outcome: tuple[str, ...] = ("error", type(error).__name__, str(error))
    else:
        outcome = ("return", next(g.name for g in graphs if g is result))

    return _Observation(tuple(events), outcome, tuple(g.state() for g in graphs))
