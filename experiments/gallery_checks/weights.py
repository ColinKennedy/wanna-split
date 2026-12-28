"""Compare reviewed minimal_branching edits using observable graph operations."""

from types import CodeType, SimpleNamespace
from typing import NamedTuple

_MISSING = object()


class Case(NamedTuple):
    """Supply the inputs for a fresh call to the original or a rewrite."""

    label: str
    weights: tuple
    result: str = "distinct"
    nodes: int = 5
    attr: str = "weight"
    default: float = 1
    preserve_attrs: bool = False
    partition: str | None = None


CASES = (
    Case("empty", (), nodes=0),
    Case("isolates", ()),
    Case("singleton", (0,), nodes=2),
    Case("ties", (5, 5, 5)),
    Case("missing", (_MISSING, _MISSING), default=-3),
    Case("mixed", (-7, 0, 9, _MISSING)),
    Case(
        "custom",
        (-2.5, _MISSING, 4.5),
        attr="cost",
        default=0.25,
        preserve_attrs=True,
        partition="gate",
    ),
    Case("invalid", (2, None)),
    Case("empty result", (5, -3), "empty"),
    # Stress the caller's assumptions about the collaborator.
    Case("same graph", (-4, 2), "same"),
    Case("shared attributes", (2, 7, -1), "shared"),
    Case("modified input", (3, 6), "mutate"),
    Case("missing result weight", (9, 1), "omit", default=4),
)


class Observation(NamedTuple):
    """Save ordered calls and state even on a partial failure."""

    events: tuple
    outcome: tuple
    graphs: tuple


class Injected(RuntimeError):
    """Stop at a specific operation, before applying its effects."""


def observe(program: CodeType, case: Case, fail_at: int = 0) -> Observation:
    """Trace one call from fresh state. Edge IDs expose shared attribute dictionaries."""
    events, graphs = [], []

    def record(*event):
        events.append(event)
        if len(events) == fail_at:
            raise Injected(fail_at)

    class Data(dict):
        def __init__(self, key, values):
            super().__init__(values)
            self.key = key

        def get(self, key, default=None):
            record("get", self.key, key, default)
            return super().get(key, default)

        def __setitem__(self, key, value):
            record("set", self.key, key, value)
            super().__setitem__(key, value)

    class Edges:
        def __init__(self, name, rows):
            self.name, self.rows = name, tuple(rows)

        def __bool__(self):
            record("has edges", self.name)
            return bool(self.rows)

        def __call__(self, *, data, default=None):
            record("edges", self.name, data, default)
            return self._iterate(data, default)

        def _iterate(self, data, default):
            for index, row in enumerate(self.rows):
                record("visit", self.name, row.key)
                yield index, index + 1, row if data is True else row.get(data, default)

    class Graph:
        def __init__(self, name, rows):
            self.name, self.edges, self.clears = name, Edges(name, rows), 0
            graphs.append(self)

        def __len__(self):
            record("nodes", self.name)
            return case.nodes

        def copy(self):
            record("copy", self.name)
            rows = (Data(("copy", i), d) for i, d in enumerate(self.edges.rows))
            return Graph("copy", rows)

        def state(self):
            rows = tuple((d.key, tuple(d.items())) for d in self.edges.rows)
            return self.name, self.clears, rows

    def clear(graph):
        record("clear", graph.state())
        graph.clears += 1

    def maximum(graph, attr, default, preserve_attrs, partition):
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
        values = {"tag": i, "gate": "open"}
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
    branch = env["minimal_branching"]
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
    except (Injected, TypeError) as error:
        outcome = ("error", type(error).__name__, str(error))
    else:
        outcome = ("return", next(g.name for g in graphs if g is result))
    return Observation(tuple(events), outcome, tuple(g.state() for g in graphs))
