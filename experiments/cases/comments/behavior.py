"""Pair requirements with the comments beside, below or above them."""

import dataclasses
import types


@dataclasses.dataclass(frozen=True)
class _Node:
    """A token of the ``requires`` list, with the comment written before it."""

    requirement: str = ""
    comment: str = ""
    is_on_same_line: bool = False
    is_comma_below: bool = False


@dataclasses.dataclass(frozen=True)
class Operator(_Node):
    """A comma or the closing bracket."""

    value: str = ","


_COMMA = Operator()
_END = Operator(value="]")

SCENARIOS = (
    (),
    (_END,),
    (_Node("foo-1"),),
    (_Node("foo-1", comment="Above"), _END),
    # The comment stands between the requirement and its comma.
    (
        _Node("foo-1"),
        Operator(comment="Before the comma", is_comma_below=True),
        _Node("bar-2"),
        _END,
    ),
    # The comment follows the comma, so it belongs to the next token.
    (
        _Node("foo-1"),
        _COMMA,
        _Node("bar-2", comment="Beside foo", is_on_same_line=True),
        _COMMA,
        Operator(value="]", comment="Beside bar", is_on_same_line=True),
    ),
    # The comment above ``bar`` says nothing about ``foo``.
    (
        _Node("foo-1", comment="Above foo"),
        _COMMA,
        _Node("bar-2", comment="Above bar"),
        _COMMA,
        _END,
    ),
    # A comment on the comma's own line, and a comma that starts a line.
    (
        _Node("foo-1"),
        Operator(comment="On the comma", is_on_same_line=True),
        _Node("bar-2"),
        Operator(comment="Loose"),
        Operator(value="]", comment="Beside the bracket", is_comma_below=True),
    ),
)


def prepare(events, scenario):
    """Answer each question about a token from what the scenario says."""
    events.get_requirement_text.side_effect = lambda node: node.requirement
    events.get_comment_from_node.side_effect = lambda node: node.comment
    events.get_multi_line_comment.side_effect = lambda node: node.comment
    events.is_comma_on_next_lines.side_effect = lambda node: node.is_comma_below
    events.is_comment_on_same_line.side_effect = lambda node: node.is_on_same_line
    return (scenario,), {
        "_get_comment_from_node": events.get_comment_from_node,
        "_get_multi_line_comment": events.get_multi_line_comment,
        "_get_requirement_text": events.get_requirement_text,
        "_is_comma_on_next_lines": events.is_comma_on_next_lines,
        "_is_comment_on_same_line": events.is_comment_on_same_line,
        "tree": types.SimpleNamespace(Operator=Operator),
    }
