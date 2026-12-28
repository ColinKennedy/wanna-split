"""Insert Rez attributes before, between and after what a package.py defines."""

import dataclasses
import types

_ATTRIBUTES = ("name", "version", "requires", "commands", "tests")


class _Marker(types.SimpleNamespace):
    """The end of the file."""


class _Node(types.SimpleNamespace):
    """Any other parso node. ``defines`` is the Rez attribute that it provides."""


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """The attribute to insert and the statements that are already in the file.

    ``assignments`` and ``definitions`` name the attributes among ``statements``
    that are written as ``requires = []`` and as ``def requires():``.
    """

    attribute: str
    statements: tuple[str, ...] = ()
    definitions: frozenset[str] = frozenset()
    has_end: bool = False
    has_prefix: bool = True
    replaces: bool = False
    is_leaf: bool = False


SCENARIOS = (
    _Scenario("requires", ("requires",), replaces=True),
    _Scenario("requires", ("requires",), replaces=True, is_leaf=True),
    _Scenario("requires"),
    _Scenario("requires", ("tests",)),
    _Scenario("requires", ("name", "version")),
    _Scenario("requires", ("name", "version"), has_end=True),
    _Scenario("tests", ("name", "version", "commands"), frozenset({"commands"})),
    _Scenario("requires", ("name", "version", "tests")),
    _Scenario("requires", ("name", "tests", "commands"), has_prefix=False),
    # Nothing can go before the first attribute.
    _Scenario("name", ("version",)),
    _Scenario("unknown", ("version",)),
)


def _get_node_with_first_prefix(node):
    return node if hasattr(node, "prefix") else None


def _make_group(kind, children):
    return _Node(kind=kind, children=children)


def _make_string(value, position, prefix):
    return _Node(value=value, position=position, prefix=prefix)


def prepare(events, scenario):
    """Build a new graph for each run, because the function edits it."""
    spacing = {"prefix": "\n"} if scenario.has_prefix else {}
    statements = [_Node(defines=name, **spacing) for name in scenario.statements]
    if scenario.has_end:
        statements.append(_Marker(defines="", prefix="\n"))

    def _find_assignment_nodes(attribute, node, inclusive):
        is_match = node.defines == attribute and attribute not in scenario.definitions
        return [node] if inclusive and is_match else []

    def _find_definition_nodes(attribute, nodes):
        return [
            node
            for node in nodes
            if node.defines == attribute and attribute in scenario.definitions
        ]

    events.find_assignment_nodes.side_effect = _find_assignment_nodes
    events.find_definition_nodes.side_effect = _find_definition_nodes
    value = _Node(value="[]", prefix="")
    node = value if scenario.is_leaf else _Node(children=[value])
    assignment = (
        _Node(children=[_Node(value="requires"), _Node(value="None")])
        if scenario.replaces
        else None
    )
    return (node, _Node(children=statements), assignment, scenario.attribute), {
        "_ATTRIBUTES": _ATTRIBUTES,
        "_kill_suffix": events.kill_suffix,
        "node_seek": types.SimpleNamespace(
            get_node_with_first_prefix=_get_node_with_first_prefix
        ),
        "parso_utility": events,
        "tree": types.SimpleNamespace(
            EndMarker=_Marker, PythonNode=_make_group, String=_make_string
        ),
    }
