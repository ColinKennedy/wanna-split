"""Read the entries of a ``help`` attribute that is a list, a string or neither."""

import copy
import dataclasses
import types


@dataclasses.dataclass
class _Leaf:
    """A token of the parsed file. The function under test sets its parent."""

    value: str
    position: tuple[int, int] = (0, 0)
    parent: object = None

    def get_code(self):
        """Give the token back as it was written, after a space."""
        return f" {self.value}"


class Operator(_Leaf):
    """A comma, a bracket or an equals sign."""


class String(_Leaf):
    """A quoted string."""


@dataclasses.dataclass
class PythonNode:
    """A group of tokens."""

    type: str
    children: list
    parent: object = None


def _bracket(*children):
    """Put brackets around the content of a list."""
    return PythonNode("atom", [Operator("["), *children, Operator("]")])


def _pair(label, path):
    """Write one entry of the list form."""
    return PythonNode("testlist_comp", [String(label), Operator(","), String(path)])


def _assign(*value):
    """Write ``help = value``."""
    return PythonNode("expr_stmt", [Operator("="), *value])


_HOME = _pair('"Home"', '"https://example.com"')
_GUIDE = _pair('"Guide"', '"docs/guide.md"')

_ENTRIES = PythonNode(
    "testlist_comp", [_bracket(_HOME), Operator(","), _bracket(_GUIDE)]
)

SCENARIOS = (
    _assign(_bracket(_ENTRIES)),
    _assign(
        _bracket(
            PythonNode(
                "testlist_comp", [_bracket(_ENTRIES), Operator(","), _bracket(_HOME)]
            )
        )
    ),
    _assign(_bracket(_HOME)),
    _assign(String('"https://example.com"')),
    _assign(String('""')),
    _assign(String("''")),
    _assign(_bracket()),
    _assign(),
)


def _iter_nested_children(node):
    """Yield everything below a node, parents first."""
    for child in getattr(node, "children", ()):
        yield child
        yield from _iter_nested_children(child)


def _is_list_root_definition(node):
    """Recognize the content of a list, as the original one-liner does."""
    return isinstance(node, PythonNode) and node.type == "testlist_comp"


def prepare(events, scenario):
    """Copy the tree, because the function changes the nodes that it finds."""
    events.iter_nested_children.side_effect = _iter_nested_children
    events.is_list_root_definition.side_effect = _is_list_root_definition
    return (copy.deepcopy(scenario),), {
        "_is_list_root_definition": events.is_list_root_definition,
        "base": types.SimpleNamespace(BaseAdapter=object),
        "node_seek": types.SimpleNamespace(
            iter_nested_children=events.iter_nested_children
        ),
        "rez_configuration": types.SimpleNamespace(DEFAULT_HELP_LABEL="Home Page"),
        "tree": types.SimpleNamespace(
            Operator=Operator, PythonNode=PythonNode, String=String
        ),
    }
