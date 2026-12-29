"""Inline the helpers of a readable function and record where each body landed.

A case's ``reference.py`` holds the entry point first and its helpers after it.
The boundaries come from this file alone. Nothing here runs the linter.

An entry point sometimes needs a name that the original never had to choose.
Write those choices as comments in ``reference.py``.

``# inline: _find.package -> dependency``
    Rename a local or parameter of ``_find``, because its caller already uses
    ``package`` for something else.
``# inline: _is_private => private``
    Hold the result of ``_is_private`` in ``private``. Use it when the call is
    part of a larger expression, e.g. ``if _is_private(plugin):``.

A helper called from a loop keeps its variables between passes once it is
inlined. A helper that can read a variable before setting it would then find
the previous value, so ``behavior.py`` has to cover such a path.
"""

import ast
import copy
import dataclasses
import json
import pathlib
import re
import typing
from collections.abc import Callable

# These run through the live Claude evaluation by default. Every other case
# with an ``expected.json`` only takes part in the offline tests.
CASES = ("archive", "levels", "links", "symlinks")
ROOT = pathlib.Path(__file__).parent / "cases"

_DIRECTIVE = re.compile(r"^# inline: (\w+)(?:\.(\w+) ->| =>) (\w+)$", re.MULTILINE)
_COMPREHENSIONS = (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)
_LOOPS = (ast.For, ast.While)
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)
_TERMINATORS = (ast.Return, ast.Raise, ast.Break, ast.Continue)
# Each rewrite takes its own kind of statement, so the node type is left open.
_Rewrite = Callable[[typing.Never, list[ast.stmt]], list[ast.stmt]]


class Unsupported(ValueError):
    """The helper has no equivalent this inliner knows how to write."""


@dataclasses.dataclass(frozen=True)
class _Names:
    """What a function binds for itself and what it expects to find outside."""

    bound: frozenset[str]
    free: frozenset[str]


@dataclasses.dataclass(frozen=True)
class _Choices:
    """The names that ``reference.py`` picks for one helper."""

    locals: dict[str, str]
    result: str | None


def recovery_cases() -> tuple[str, ...]:
    """Find every case whose original boundaries are known."""
    return tuple(sorted(path.parent.name for path in ROOT.glob("*/expected.json")))


def _read_directives(reference: str, helper: str) -> tuple[dict[str, str], str | None]:
    """Collect the renamed locals and result that the directives choose."""
    renamed = {}
    result = None

    for name, local, chosen in _DIRECTIVE.findall(reference):
        if name != helper:
            continue

        if local:
            renamed[local] = chosen
        else:
            result = chosen

    return renamed, result


def _read_choices(reference: str, helper: str) -> _Choices:
    """Collect the comments that name locals and results of ``helper``."""
    renamed, result = _read_directives(reference, helper)

    return _Choices(renamed, result)


def _children(node: ast.AST) -> tuple[ast.AST, ...]:
    return tuple(ast.iter_child_nodes(node))


def inspect_names(function: ast.FunctionDef) -> _Names:
    """Separate a function's own names from the globals it reads.

    Comprehensions, lambdas and nested functions keep their variables to
    themselves. Those can neither clash with the caller nor count as globals.
    """
    bound = {node.arg for node in ast.walk(function.args) if isinstance(node, ast.arg)}
    loaded: set[str] = set()

    def visit(node: ast.AST, hidden: frozenset[str]) -> None:
        if isinstance(node, _COMPREHENSIONS):
            hidden = hidden | {
                item.id
                for generator in node.generators
                for item in ast.walk(generator.target)
                if isinstance(item, ast.Name)
            }

        if isinstance(node, ast.Lambda):
            hidden = hidden | {
                item.arg for item in ast.walk(node.args) if isinstance(item, ast.arg)
            }

        if isinstance(node, ast.FunctionDef):
            bound.add(node.name)
            loaded.update(inspect_names(node).free - hidden)

            return

        if isinstance(node, ast.Name) and node.id not in hidden:
            (loaded if isinstance(node.ctx, ast.Load) else bound).add(node.id)

        if isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)

        if isinstance(node, (ast.MatchAs, ast.MatchStar)) and node.name:
            bound.add(node.name)

        if isinstance(node, ast.ClassDef):
            bound.add(node.name)

        if isinstance(node, ast.alias):
            bound.add(node.asname or node.name.split(".")[0])

        for child in _children(node):
            visit(child, hidden)

    for statement in function.body:
        visit(statement, frozenset())

    return _Names(frozenset(bound), frozenset(loaded - bound))


class _Rename(ast.NodeTransformer):
    """Apply the names chosen in ``reference.py`` to a copy of a helper."""

    def __init__(self, names: dict[str, str]) -> None:
        self._names = names

    def visit_Name(self, node: ast.Name) -> ast.Name:
        """Rename a read, a write or a deletion."""
        node.id = self._names.get(node.id, node.id)

        return node

    def visit_arg(self, node: ast.arg) -> ast.arg:
        """Rename a parameter."""
        node.arg = self._names.get(node.arg, node.arg)

        return node

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.AST:
        """Rename ``except ... as name``, which is a plain string in the tree."""
        node.name = self._names.get(node.name, node.name) if node.name else None

        return self.generic_visit(node)


def _returns(node: ast.AST | list[ast.stmt]) -> bool:
    """Check for a ``return`` that belongs to the helper itself."""
    if isinstance(node, list):
        return any(map(_returns, node))

    if isinstance(node, SCOPES):
        return False

    return isinstance(node, ast.Return) or any(map(_returns, _children(node)))


def _breaks(node: ast.AST) -> bool:
    """Check for a ``break`` that would leave the loop around ``node``."""
    if isinstance(node, (*_LOOPS, *SCOPES)):
        # A loop's ``else`` runs outside of it, so its ``break`` is ours.
        return any(map(_breaks, getattr(node, "orelse", ())))

    return isinstance(node, ast.Break) or any(map(_breaks, _children(node)))


def _is_endless(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.While)
        and isinstance(node.test, ast.Constant)
        and bool(node.test.value)
        and not any(map(_breaks, node.body))
    )


def _ends(body: list[ast.stmt]) -> bool:
    """Check that no path carries on to the statement after ``body``."""
    if not body:
        return False

    last = body[-1]

    if isinstance(last, ast.If):
        return _ends(last.body) and _ends(last.orelse)

    if isinstance(last, ast.With):
        return _ends(last.body)

    if isinstance(last, ast.Try):
        main = _ends(last.orelse) or _ends(last.body)
        handled = all(_ends(handler.body) for handler in last.handlers)

        return _ends(last.finalbody) or (main and handled)

    if isinstance(last, ast.Match):
        return _is_exhaustive(last) and all(_ends(case.body) for case in last.cases)

    return isinstance(last, _TERMINATORS) or _is_endless(last)


def _is_exhaustive(node: ast.Match) -> bool:
    last = node.cases[-1]

    return (
        last.guard is None
        and isinstance(last.pattern, ast.MatchAs)
        and last.pattern.pattern is None
    )


def _negate(test: ast.expr) -> ast.expr:
    """Write the opposite of a condition the way a person would."""
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        return test.operand

    if isinstance(test, ast.Compare) and len(test.ops) == 1:
        opposites = {
            ast.Is: ast.IsNot,
            ast.IsNot: ast.Is,
            ast.In: ast.NotIn,
            ast.NotIn: ast.In,
        }
        opposite = opposites.get(type(test.ops[0]))

        if opposite:
            return ast.Compare(test.left, [opposite()], test.comparators)

    return ast.UnaryOp(ast.Not(), test)


class _Returns:
    """Rewrite early returns as assignments that skip the rest of the helper.

    Every rewrite keeps the order of evaluation. Code after a ``return`` moves
    into an ``else`` and a ``return`` inside a loop becomes a ``break``.
    """

    def __init__(self, target: ast.expr | None) -> None:
        self._target = target

    def _give(self, value: ast.expr | None) -> list[ast.stmt]:
        """Hand a result over. A caller that ignores it still pays for its calls."""
        if self._target is None:
            has_effect = value and any(
                isinstance(node, ast.Call) for node in ast.walk(value)
            )

            return [ast.Expr(value)] if value and has_effect else []

        value = value or ast.Constant(None)

        if ast.unparse(value) == ast.unparse(self._target):
            return []

        return [ast.Assign([copy.deepcopy(self._target)], value)]

    def _require_rewrite(
        self,     rewrites: "dict[type[ast.stmt], _Rewrite]", statement: ast.stmt
    ) -> "_Rewrite":
        """Find the rewrite for a statement that returns."""
        rewrite = rewrites.get(type(statement))

        if rewrite is None:
            raise Unsupported(ast.unparse(statement))

        return rewrite

    def settle(self, body: list[ast.stmt]) -> list[ast.stmt]:
        """Rewrite a block whose end is also the end of the helper."""
        for index, statement in enumerate(body):
            if not _returns(statement):
                continue

            before, rest = body[:index], body[index + 1 :]

            if isinstance(statement, ast.Return):
                return before + self._give(statement.value)

            rewrites: dict[type[ast.stmt], _Rewrite] = {
                ast.If: self._if,
                ast.For: self._loop,
                ast.While: self._loop,
                ast.Try: self._try,
                ast.With: self._with,
                ast.Match: self._match,
            }
            rewrite = self._require_rewrite(rewrites, statement)

            return before + rewrite(typing.cast("typing.Never", statement), rest)

        return body if _ends(body) or self._target is None else body + self._give(None)

    def _if(self, node: ast.If, rest: list[ast.stmt]) -> list[ast.stmt]:
        """Send the path that carries on through the rest of the helper."""
        if _ends(node.body):
            other = node.orelse + rest

            if not _returns(other) and _ends(other):
                # ``if ok: return value`` before a ``raise`` is a guard.
                return [ast.If(_negate(node.test), other, []), *self.settle(node.body)]

            body, orelse = self.settle(node.body), self.settle(other)
        elif node.orelse and _ends(node.orelse):
            body, orelse = self.settle(node.body + rest), self.settle(node.orelse)
        elif not rest:
            body, orelse = self.settle(node.body), self.settle(node.orelse)
        else:
            raise Unsupported(f"Two paths reach the code after: {ast.unparse(node)}")

        if body:
            return [ast.If(node.test, body, orelse)]

        return (
            [ast.If(_negate(node.test), orelse, [])]
            if orelse
            else [ast.Expr(node.test)]
        )

    def _loop(self, node: ast.For | ast.While, rest: list[ast.stmt]) -> list[ast.stmt]:
        """Leave with ``break``. The loop's ``else`` holds what came after it."""
        endless = _is_endless(node)

        if node.orelse or any(map(_breaks, node.body)):
            raise Unsupported(f"The loop already has an exit: {ast.unparse(node)}")

        node.body = self._leave(node.body)
        node.orelse = [] if endless else self.settle(rest)

        return [node]

    def _leave(self, body: list[ast.stmt]) -> list[ast.stmt]:
        """Replace each ``return`` directly within a loop body."""
        output: list[ast.stmt] = []

        for index, statement in enumerate(body):
            if isinstance(statement, _LOOPS) and _returns(statement):
                if statement.orelse or any(map(_breaks, statement.body)):
                    raise Unsupported(
                        f"The loop already has an exit: {ast.unparse(statement)}"
                    )

                # Two loops to leave. The inner ``else`` carries on with the
                # outer loop, so only a found result reaches the last break.
                statement.body = self._leave(statement.body)
                following = self._leave(body[index + 1 :])
                carries_on = [] if _ends(following) else [ast.Continue()]
                statement.orelse = following + carries_on

                return [*output, statement, ast.Break()]

            output.extend(self._leave_statement(statement))

        return output

    def _leave_statement(self, statement: ast.stmt) -> list[ast.stmt]:
        if isinstance(statement, ast.Return):
            return [*self._give(statement.value), ast.Break()]

        if not _returns(statement):
            return [statement]

        for block in _blocks(statement):
            if any(isinstance(item, _LOOPS) and _returns(item) for item in block):
                raise Unsupported(
                    f"A branch hides a nested loop: {ast.unparse(statement)}"
                )

            block[:] = [new for item in block for new in self._leave_statement(item)]

        return [statement]

    def _settle_handlers(self, node: ast.Try, rest: list[ast.stmt]) -> bool:
        """Rewrite the handlers and report whether the main path ends."""
        falling = [handler for handler in node.handlers if not _ends(handler.body)]
        main_ends = _ends(node.body) or _ends(node.orelse)

        if rest and len(falling) + (not main_ends) > 1:
            raise Unsupported(f"Two paths reach the code after: {ast.unparse(node)}")

        for handler in node.handlers:
            extra = rest if handler in falling else []
            handler.body = self.settle(handler.body + extra) or [ast.Pass()]

        return main_ends

    def _try(self, node: ast.Try, rest: list[ast.stmt]) -> list[ast.stmt]:
        """Keep the rest out of the handlers' reach by putting it in ``else``."""
        if _returns(node.finalbody) or (node.finalbody and rest):
            raise Unsupported(f"The cleanup has to stay last: {ast.unparse(node)}")

        if _returns(node.body) and node.orelse:
            raise Unsupported(f"A return skips the else: {ast.unparse(node)}")

        main_ends = self._settle_handlers(node, rest)

        if _returns(node.body):
            if rest and not _ends(node.body):
                raise Unsupported(f"Only some paths return: {ast.unparse(node)}")

            node.body = self.settle(node.body) or [ast.Pass()]
        elif not _ends(node.body):
            node.orelse = self.settle(node.orelse + ([] if main_ends else rest))

        return [node]

    def _with(self, node: ast.With, rest: list[ast.stmt]) -> list[ast.stmt]:
        if rest:
            raise Unsupported(f"The rest runs after the exit: {ast.unparse(node)}")

        node.body = self.settle(node.body) or [ast.Pass()]

        return [node]

    def _match(self, node: ast.Match, rest: list[ast.stmt]) -> list[ast.stmt]:
        """Give the subjects that match nothing a case of their own."""
        falling = [case for case in node.cases if not _ends(case.body)]
        exhaustive = _is_exhaustive(node)

        if rest and len(falling) + (not exhaustive) > 1:
            raise Unsupported(f"Two paths reach the code after: {ast.unparse(node)}")

        for case in node.cases:
            extra = rest if case in falling else []
            case.body = self.settle(case.body + extra) or [ast.Pass()]

        if not exhaustive:
            default = self.settle(rest)

            if default:
                node.cases.append(ast.match_case(ast.MatchAs(), None, default))

        return [node]


def _blocks(statement: ast.stmt) -> list[list[ast.stmt]]:
    """List every suite of a compound statement, to edit in place."""
    blocks = [
        getattr(statement, field)
        for field in ("body", "orelse", "finalbody")
        if isinstance(getattr(statement, field, None), list)
    ]
    blocks.extend(handler.body for handler in getattr(statement, "handlers", ()))
    blocks.extend(case.body for case in getattr(statement, "cases", ()))

    return blocks


def called_name(node: ast.AST) -> str | None:
    """Name the helper behind ``_find()``, ``self._find()`` or ``cls._find()``."""
    if not isinstance(node, ast.Call):
        return None

    function = node.func

    if isinstance(function, ast.Name):
        return function.id

    if (
        isinstance(function, ast.Attribute)
        and isinstance(function.value, ast.Name)
        and function.value.id in ("self", "cls")
    ):
        return function.attr

    return None


def _first_call(
    statement: ast.stmt, helpers: dict[str, ast.FunctionDef]
) -> ast.Call | None:
    """Find a helper call that can run just before the rest of ``statement``.

    Moving it earlier is only safe if nothing else happens first and if the
    statement always gets to it. ``a and _find()`` may never call the helper.
    """
    if isinstance(
        statement, (ast.If, ast.Match, ast.Return, ast.Expr, ast.Assign, ast.AugAssign)
    ):
        expression = getattr(statement, "test", None) or getattr(
            statement, "subject", None
        )
        expression = expression or getattr(statement, "value", None)
    elif isinstance(statement, ast.For):
        expression = statement.iter
    else:
        return None

    def visit(node: ast.AST | None) -> tuple[ast.Call | None, bool]:
        """Return the call, and whether something with an effect came first."""
        if node is None or isinstance(node, (ast.Name, ast.Constant)):
            return None, False

        if called_name(node) in helpers:
            return typing.cast("ast.Call", node), False

        if isinstance(node, (*_COMPREHENSIONS, ast.Lambda)):
            return None, True

        ordered = _children(node)

        if isinstance(node, (ast.BoolOp, ast.IfExp)):
            ordered = (node.test,) if isinstance(node, ast.IfExp) else (node.values[0],)

        for child in ordered:
            found, blocked = visit(child)

            if found or blocked:
                return found, blocked

        return None, isinstance(node, (ast.Call, ast.Subscript, ast.BoolOp, ast.IfExp))

    return visit(expression)[0]


class _Replace(ast.NodeTransformer):
    """Swap one call for the name that now holds its result."""

    def __init__(self, call: ast.Call, name: str) -> None:
        self._call = call
        self._name = name

    def visit(self, node: ast.AST) -> ast.AST:
        """Replace the exact node. An equal call elsewhere stays."""
        if node is self._call:
            return ast.Name(self._name, ast.Load())

        return typing.cast("ast.AST", super().visit(node))


class _Inliner:
    """Expand calls in one entry point and remember which statements are new."""

    def __init__(
        self,
        reference: str,
        caller: ast.FunctionDef,
        helpers: list[ast.FunctionDef],
    ) -> None:
        self._reference = reference
        self._helpers = {helper.name: helper for helper in helpers}
        self._caller = inspect_names(caller)
        self._mentions = frozenset(
            node.id for node in ast.walk(caller) if isinstance(node, ast.Name)
        )
        self._bound: dict[str, frozenset[str]] = {"": self._caller.bound}
        self._free: dict[str, frozenset[str]] = {}
        self.groups: dict[str, list[ast.stmt]] = {}

    def expand(self, body: list[ast.stmt]) -> list[ast.stmt]:
        """Expand every statement of a block, then the blocks inside of it."""
        output: list[ast.stmt] = []

        for statement in body:
            call = _first_call(statement, self._helpers)

            if call is None:
                for block in _blocks(statement):
                    block[:] = self.expand(block)

                output.append(statement)

                continue

            group, remaining = self._inline(statement, call)
            name = typing.cast("str", called_name(call))
            count = sum(key.split(" ")[0] == name for key in self.groups)
            self.groups[f"{name} {count + 1}" if count else name] = group
            output.extend(group)

            if remaining is not None:
                output.extend(self.expand([remaining]))

        return output

    def check(self, body: list[ast.stmt]) -> None:
        """Refuse a result that would run different code from the original."""
        for node in ast.walk(ast.Module(body, [])):
            if called_name(node) in self._helpers:
                raise Unsupported(f"Still called: {ast.unparse(node)}")

        missing = [name for name in self._helpers if name not in self.groups]

        if missing:
            raise Unsupported(f"Unexpanded helpers: {missing}")

        for name, free in self._free.items():
            for other, bound in self._bound.items():
                if name != other and free & bound:
                    raise Unsupported(
                        f"{other or 'The caller'} hides {free & bound} from {name}"
                    )

    def _inline(
        self, statement: ast.stmt, call: ast.Call
    ) -> tuple[list[ast.stmt], ast.stmt | None]:
        """Return the new statements and whatever is left of the old one."""
        name = typing.cast("str", called_name(call))
        choices = _read_choices(self._reference, name)
        helper = copy.deepcopy(self._helpers[name])
        remaining = None
        whole = getattr(statement, "value", None) is call
        target: ast.expr | None

        if choices.result:
            target = ast.Name(choices.result, ast.Store())

            if choices.result in self._mentions:
                raise Unsupported(f"The caller already uses {choices.result}")

            replaced = _Replace(call, choices.result).visit(statement)
            remaining = typing.cast("ast.stmt", replaced)
        elif (
            whole and isinstance(statement, ast.Assign) and len(statement.targets) == 1
        ):
            target = statement.targets[0]
        elif whole and isinstance(statement, ast.Expr):
            target = None
        elif whole and isinstance(statement, ast.Return):
            # The helper finishes the caller, so its own returns still work.
            body = helper.body if _ends(helper.body) else [*helper.body, ast.Return()]

            return self._bind(helper, call, choices, frozenset()) + body, None
        else:
            raise Unsupported(f"Name the result with '# inline: {name} => ...'")

        targets = frozenset(
            node.id
            for node in ast.walk(target or ast.Pass())
            if isinstance(node, ast.Name)
        )
        bindings = self._bind(helper, call, choices, targets)
        body = _Returns(target).settle(helper.body)

        return bindings + body, remaining

    def _bind(
        self,
        helper: ast.FunctionDef,
        call: ast.Call,
        choices: _Choices,
        targets: frozenset[str],
    ) -> list[ast.stmt]:
        """Assign each argument in the order the call evaluates it."""
        if any(isinstance(argument, ast.Starred) for argument in call.args) or any(
            keyword.arg is None for keyword in call.keywords
        ):
            raise Unsupported(ast.unparse(call))

        _Rename(choices.locals).visit(helper)
        arguments = helper.args

        if arguments.vararg or arguments.kwarg:
            raise Unsupported(f"{helper.name} collects its arguments")

        formals = [item.arg for item in (*arguments.posonlyargs, *arguments.args)]
        decorators = set(map(ast.unparse, helper.decorator_list))

        if decorators - {"staticmethod", "classmethod"}:
            raise Unsupported(f"Inlining {helper.name} loses {sorted(decorators)}")

        is_static = "staticmethod" in decorators
        receiver = getattr(call.func, "value", None)

        if receiver and not is_static:
            if formals[:1] != [receiver.id]:
                raise Unsupported(f"{helper.name} renames {receiver.id}")

            formals = formals[1:]

        given = dict(zip(formals, call.args))

        for keyword in call.keywords:
            argument = typing.cast("str", keyword.arg)
            given[choices.locals.get(argument, argument)] = keyword.value

        defaults = dict(zip(reversed(formals), reversed(arguments.defaults)))
        defaults.update(
            (item.arg, default)
            for item, default in zip(arguments.kwonlyargs, arguments.kw_defaults)
            if default is not None
        )
        given.update(
            (key, value) for key, value in defaults.items() if key not in given
        )

        names = inspect_names(helper)
        written = {
            node.id
            for statement in helper.body
            for node in ast.walk(statement)
            if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load)
        }
        shared = {
            key
            for key, value in given.items()
            if isinstance(value, ast.Name) and value.id == key and key not in written
        }
        clashes = (names.bound & self._mentions) - shared - targets - {"self", "cls"}

        if clashes:
            raise Unsupported(
                f"{helper.name} and its caller both use {sorted(clashes)}"
            )

        self._bound[helper.name] = names.bound - shared - {"self", "cls"}
        self._free[helper.name] = names.free

        return [
            ast.Assign([ast.Name(key, ast.Store())], copy.deepcopy(value))
            for key, value in given.items()
            if not (isinstance(value, ast.Name) and value.id == key)
        ]


def _drop_docstring(function: ast.FunctionDef) -> None:
    if ast.get_docstring(function, clean=False) is not None:
        function.body = function.body[1:]


def list_functions(
    module: ast.Module,
) -> list[tuple[ast.Module | ast.ClassDef, ast.FunctionDef]]:
    """List functions and methods in order, along with what contains them."""
    output: list[tuple[ast.Module | ast.ClassDef, ast.FunctionDef]] = []

    for node in module.body:
        if isinstance(node, ast.FunctionDef):
            output.append((module, node))

        if isinstance(node, ast.ClassDef):
            output.extend(
                (node, item) for item in node.body if isinstance(item, ast.FunctionDef)
            )

    return output


def _statements(module: ast.Module) -> list[ast.stmt]:
    return [node for node in ast.walk(module) if isinstance(node, ast.stmt)]


def _collect_ranges(
    inliner: _Inliner, lines: dict[int, tuple[int, int]], source: str
) -> dict[str, list[int]]:
    """Give the inclusive lines of each helper group."""
    expected: dict[str, list[int]] = {}

    for name, group in inliner.groups.items():
        start, end = lines[id(group[0])][0], lines[id(group[-1])][1]

        if source.splitlines()[start - 1].lstrip().startswith("elif "):
            raise Unsupported(f"{name} begins inside of an elif")

        expected[name] = [start, end]

    return expected


def _locate_groups(
    inliner: _Inliner, module: ast.Module, source: str
) -> dict[str, list[int]]:
    """Find the lines that each expanded helper fills in the printed source."""
    printed = ast.parse(source)

    if ast.dump(printed) != ast.dump(ast.parse(ast.unparse(module))):
        raise AssertionError("Printing the module is not stable")

    # Printing keeps the shape of the tree, so both walks visit the same
    # statements in the same order.
    before, after = _statements(module), _statements(printed)

    if list(map(type, before)) != list(map(type, after)):
        raise AssertionError("Printing the module changed its statements")

    lines = {
        id(old): (new.lineno, typing.cast("int", new.end_lineno))
        for old, new in zip(before, after)
    }
    expected = _collect_ranges(inliner, lines, source)

    return expected


def inline(reference: str) -> tuple[str, dict[str, list[int]]]:
    """Expand each helper and give the inclusive lines that its body fills.

    Raises:
        Unsupported: If a rewrite would change behavior, or needs a name that
            ``reference`` does not provide.
    """
    module = ast.parse(reference)
    (_, caller), *helpers = list_functions(module)

    for _, function in list_functions(module):
        _drop_docstring(function)

    inliner = _Inliner(reference, caller, [helper for _, helper in helpers])
    caller.body = inliner.expand(caller.body)
    inliner.check(caller.body)

    for owner, helper in helpers:
        owner.body.remove(helper)

    source = ast.unparse(ast.fix_missing_locations(module)) + "\n"
    expected = _locate_groups(inliner, module, source)

    return source, expected


def write(case: str) -> dict[str, list[int]]:
    """Regenerate the snapshots of one case."""
    directory = ROOT / case
    source, expected = inline((directory / "reference.py").read_text(encoding="utf8"))
    (directory / "source.py").write_text(source, encoding="utf8", newline="\n")
    (directory / "expected.json").write_text(
        json.dumps(expected) + "\n", encoding="utf8", newline="\n"
    )

    return expected


if __name__ == "__main__":
    for path in sorted(ROOT.glob("*/reference.py")):
        print(path.parent.name, write(path.parent.name))
