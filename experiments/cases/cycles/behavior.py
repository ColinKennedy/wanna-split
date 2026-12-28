"""Explain failed resolves whose graph has a cycle, a conflict, both or neither.

A node whose name starts with ``?`` is a request. The others are packages.
"""

import typing


class _Graph(typing.NamedTuple):
    """The parts of a graph that the function reads by itself."""

    edge_properties: dict[tuple[str, str], dict[str, str]]
    node_neighbors: dict[str, tuple[str, ...]]


class _Scenario(typing.NamedTuple):
    """The initial requests, and edges as ``(from, to, label)``."""

    requests: tuple[str, ...] = ()
    edges: tuple[tuple[str, str, str], ...] = ()


_CYCLE = (
    ("?foo", "foo-1", ""),
    ("foo-1", "bar-1", ""),
    ("bar-1", "?baz", ""),
    ("?baz", "baz-1", ""),
    ("baz-1", "bar-1", "CYCLE"),
)
_CONFLICT = (
    ("?tool", "tool-3", ""),
    ("tool-3", "?lib-1", ""),
    ("?lib-1", "?lib-2", "CONFLICT"),
    ("?other", "other-1", ""),
    ("other-1", "?lib-2", ""),
    ("?lib-2", "lib-2", ""),
)

SCENARIOS = (
    _Scenario(),
    _Scenario(("?foo",), (("?foo", "foo-1", ""),)),
    _Scenario(("?foo", "?baz", "?alone"), (*_CYCLE, ("?alone", "alone-1", ""))),
    _Scenario((), _CYCLE),
    _Scenario(("?tool", "?other", "?alone"), _CONFLICT),
    _Scenario(("?other",), (*_CONFLICT, ("other-1", "end-1", ""))),
    _Scenario(("?tool", "?foo"), (*_CONFLICT, *_CYCLE)),
)


def prepare(events, scenario):
    """Build the graph, in which every node knows where its edges lead."""
    nodes = dict.fromkeys(scenario.requests)
    nodes.update(dict.fromkeys(node for edge in scenario.edges for node in edge[:2]))
    graph = _Graph(
        {(start, end): {"label": label} for start, end, label in scenario.edges},
        {
            node: tuple(end for start, end, _ in scenario.edges if start == node)
            for node in nodes
        },
    )
    events.iter_init_request_nodes.return_value = scenario.requests
    events.get_node_label.side_effect = lambda _, node: node.strip("?").upper()
    events.is_request_node.side_effect = lambda _, node: node.startswith("?")
    return (graph,), {
        "_get_node_label": events.get_node_label,
        "_is_request_node": events.is_request_node,
        "_iter_init_request_nodes": events.iter_init_request_nodes,
    }
