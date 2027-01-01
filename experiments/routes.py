"""Find out what has to happen for a function to get to one of its statements.

Runs that flip a coin at every ``if`` rarely get through several of them. A route
says which way to go at the ones that matter. It may ask for something that the
values rule out, such as ``x is None`` right after ``x = 1``. That does no harm,
because the original and the split function take the same route.
"""

import ast
import collections.abc
import types
import typing

Place = tuple[int, int]
# A node, the name of one of its blocks and a position in there.
_Step = tuple[ast.AST, str, int]

_ENDINGS = (ast.Return, ast.Raise, ast.Break, ast.Continue)
_EXITS = (ast.Return, ast.Raise)
_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)


class Route(typing.NamedTuple):
    """How to answer the tests of some statements. Others decide for themselves."""

    answers: collections.abc.Mapping[Place, bool] = types.MappingProxyType({})
    # Whether the statement is in an ``except`` clause.
    needs_error: bool = False
    # Whether this leads anywhere, or only says to run as usual.
    is_directed: bool = False


def find_place(node: ast.stmt) -> Place:
    """Get the line and column, which a statement keeps when it moves."""
    return node.lineno, node.col_offset


def _find_way(node: ast.AST, target: Place) -> tuple[_Step, ...]:
    """List each parent of a statement with the block and position that lead there."""
    for field, value in ast.iter_fields(node):
        if not isinstance(value, list):
            continue

        for index, child in enumerate(value):
            if not isinstance(child, (ast.stmt, ast.excepthandler, ast.match_case)):
                break

            step = (node, field, index)

            if isinstance(child, ast.stmt) and find_place(child) == target:
                return (step,)

            if not isinstance(child, _FUNCTIONS) and (way := _find_way(child, target)):
                return (step, *way)

    return ()


def _avoid(
    statements: list[ast.stmt], endings: tuple[type[ast.stmt], ...]
) -> dict[Place, bool]:
    """Answer the tests in front of a statement so that they do not end the block."""
    answers: dict[Place, bool] = {}

    for statement in statements:
        if isinstance(statement, _FUNCTIONS):
            continue

        if isinstance(statement, ast.If):
            if isinstance(statement.body[-1], endings):
                answers[find_place(statement)] = False
            elif statement.orelse and isinstance(statement.orelse[-1], endings):
                answers[find_place(statement)] = True

        # A loop in front may need its own ``break``.
        inner = endings if isinstance(statement, ast.If) else _EXITS

        for _, value in ast.iter_fields(statement):
            if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                answers |= _avoid(value, inner)

    return answers


def _enter(step: _Step, *, is_last: bool) -> dict[Place, bool]:
    """Answer the tests that lead to one position, or past it if it is the last."""
    node, field, index = step
    block = typing.cast("list[ast.AST]", getattr(node, field))[: index + is_last]
    answers = _avoid(
        [item for item in block if isinstance(item, ast.stmt)], _ENDINGS
    )

    if isinstance(node, (ast.If, ast.While)):
        answers[find_place(node)] = field == "body"

    return answers


def _follow(way: tuple[_Step, ...], *, goes_past: bool) -> dict[Place, bool]:
    """Answer every test on the way. An inner one is later and wins."""
    return {
        place: answer
        for step in way
        for place, answer in _enter(
            step, is_last=goes_past and step == way[-1]
        ).items()
    }


def find_end(node: ast.stmt) -> Place:
    """Make up a place behind a statement. No statement has a negative line."""
    return -node.lineno, node.col_offset


def find_route(function: ast.stmt, target: Place) -> Route:
    """Plan the way to a statement through every ``if`` and loop around it.

    A place from ``find_end`` leads through the statement and out of it again.
    """
    line, column = target
    way = _find_way(function, (abs(line), column))
    needs_error = any(isinstance(node, ast.ExceptHandler) for node, _, _ in way)

    return Route(_follow(way, goes_past=line < 0), needs_error, True)


def _list_own(node: ast.AST) -> collections.abc.Iterator[ast.AST]:
    """List what belongs to a statement itself, without the statements inside."""
    for child in ast.iter_child_nodes(node):
        if not isinstance(child, ast.stmt):
            yield child

            yield from _list_own(child)


def _find_names(node: ast.stmt, context: type[ast.expr_context]) -> frozenset[str]:
    return frozenset(
        item.id
        for item in _list_own(node)
        if isinstance(item, ast.Name) and isinstance(item.ctx, context)
    )


def find_readers(
    function: ast.stmt, moved: collections.abc.Iterable[ast.stmt]
) -> tuple[Place, ...]:
    """List the statements that use something which the ``moved`` ones have set.

    A value in the wrong place only shows once somebody reads it.
    """
    names = frozenset().union(*(_find_names(item, ast.Store) for item in moved))

    return tuple(
        find_place(node)
        for node in ast.walk(function)
        if isinstance(node, ast.stmt) and _find_names(node, ast.Load) & names
    )


def find_risky(function: ast.stmt) -> frozenset[Place]:
    """Find the statements whose errors a handler of the function may catch."""
    return frozenset(
        find_place(node)
        for block in ast.walk(function)
        if isinstance(block, (ast.Try, ast.TryStar))
        for statement in block.body
        for node in ast.walk(statement)
        if isinstance(node, ast.stmt)
    )
