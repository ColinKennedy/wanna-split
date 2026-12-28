"""Drop one name from fake ``from ... import ...`` trees, wherever its comma sits."""

import dataclasses
import types


class _Node:
    """A parso node. It prints its whole statement, so that removals show up."""

    parent = None

    def __init__(self, value="", children=()):
        self.value = value
        self.children = children
        for child in children:
            child.parent = self

    def text(self):
        """Join this node's leaves the way they appear in the code."""
        return " ".join([self.value, *(child.text() for child in self.children)])

    def __repr__(self):
        root = self
        while root.parent:
            root = root.parent
        return f"{self.value!r} in {root.text()!r}"


class Name(_Node):
    """A name that is imported or imported from."""


class Operator(_Node):
    """A comma or a parenthesis."""


class Keyword(_Node):
    """``from``, ``import`` or ``as``."""


class PythonNode(_Node):
    """A group of nodes that parso understood."""


class PythonErrorNode(_Node):
    """A group of nodes that parso could not make sense of."""


class ImportFrom(_Node):
    """The complete statement."""


class _MiscountedList(list):
    """Overlooks its last item. A plain list never reaches the first guard."""

    def __len__(self):
        return super().__len__() - 1


@dataclasses.dataclass(frozen=True)
class _Scenario:
    """An import statement and the name to remove from it."""

    names: tuple[str, ...]
    target: str
    group: type[_Node] = PythonNode
    container: type[list] = list
    comma: str = ","


SCENARIOS = (
    _Scenario(("bar", "fizz"), "bar"),
    _Scenario(("bar", "fizz"), "fizz"),
    _Scenario(("bar", "fizz", "buzz"), "fizz"),
    _Scenario(("bar as b", "fizz"), "bar"),
    _Scenario(("bar", "fizz"), "fizz", comma=";"),
    _Scenario(("bar", "fizz"), "bar", group=PythonErrorNode),
    _Scenario(("bar", "fizz"), "fizz", container=_MiscountedList),
    # Without a sibling there is no group, and nothing left to look at.
    _Scenario(("bar",), "bar"),
    _Scenario(("bar",), "bar", group=ImportFrom),
    # The name was never part of an import.
    _Scenario((), "bar"),
)


def _is_alias(node):
    return isinstance(node, Keyword) and node.value == "as"


def _parse(scenario):
    """Build the tree and find the node to remove."""
    found = Name(scenario.target)
    items = []
    for text in scenario.names:
        name, *alias = text.split(" as ")
        node = found if name == scenario.target else Name(name)
        if alias:
            node = PythonNode(children=[node, Keyword("as"), Name(*alias)])
        if items:
            items.append(Operator(scenario.comma))
        items.append(node)
    if items:
        ImportFrom(
            "from foo import", [scenario.group(children=scenario.container(items))]
        )
    return found


def prepare(events, scenario):
    """Parse the statement again for each run, because the function edits it."""
    return (_parse(scenario),), {
        "_is_alias": _is_alias,
        "tree": types.SimpleNamespace(
            ImportFrom=ImportFrom, Operator=Operator, PythonNode=PythonNode
        ),
    }
