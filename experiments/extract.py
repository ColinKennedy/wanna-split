"""Move the lines that wanna-split suggests into a helper, exactly as it describes them.

``python -B extract.py wanna-split FOLDER`` asks the wanna-split executable about every Python
file in a folder and lists each suggestion that would change what the code does.
It only parses and compiles those files. It never runs them, so the folder may
hold code from anywhere.

``extract`` writes the new program. ``find_problems`` explains why an interface
is wrong, and ``find_interface`` works out the right one. Both follow every path
through the bytecode that Python makes of the function. wanna-split follows a syntax
tree with code of its own, so a mistake in one should not hide in the other.

Some differences go unnoticed: an object that lives longer because the caller
still holds it, and a ``with`` that hides errors although neither ``suppress``
nor ``raises`` is part of its name. An object that cleans up after itself is only
known by the name of its class, see ``SELF_CLEANING``, and nobody follows it into
another call, which may keep it alive. A nested function that shares a changing
variable is always reported, even if nothing calls it after the change. This
needs Python 3.12 or later.

``replay.py`` runs the code instead and compares what happens.
"""

import argparse
import ast
import collections
import collections.abc
import concurrent.futures
import copy
import dis
import itertools
import pathlib
import symtable
import types
import typing

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from . import cli_report
else:
    import cli_report

_Function = ast.FunctionDef | ast.AsyncFunctionDef
_Names = frozenset[str]
_Events = frozenset[tuple[str, str]]
_Item = typing.TypeVar("_Item")
_Comprehension = ast.ListComp | ast.SetComp | ast.DictComp | ast.GeneratorExp

_BATCH = 60
_ASSIGNMENT, _FALLBACK, _YIELD_FROM = "assignment", "fallback_none", "yield_from"
_UNSUPPORTED = ("caller_append", "success_flag")
_ADVICE = (_ASSIGNMENT, _FALLBACK, _YIELD_FROM, *_UNSUPPORTED)
# The value that a helper returns for a store which stays in the caller.
RESULT = "_helper_result"
# A statement with this comment, or a constant of this kind, is not in the original.
ADDED = "added"
_FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
_LOOPS = (ast.For, ast.AsyncFor, ast.While)
_ENDINGS = (ast.Return, ast.Raise, ast.Break, ast.Continue)
_SCOPES = (*_FUNCTIONS, ast.ClassDef, ast.Lambda)
_NAMED = (
    *_FUNCTIONS,
    ast.ClassDef,
    ast.ExceptHandler,
    ast.MatchAs,
    ast.MatchStar,
)
_WAITS = (ast.Await, ast.AsyncFor, ast.AsyncWith)
_SUSPENSIONS = (ast.Yield, ast.YieldFrom, *_WAITS)

# These look at the function that calls them, which would now be the helper.
_FRAME_READERS = frozenset(("_getframe", "_getframemodulename", "currentframe"))
# So do these builtins. A method such as ``dialog.exec()`` only shares the name.
_BUILTIN_FRAME_READERS = frozenset(("eval", "exec"))
_FRAME_READERS_WITHOUT_ARGUMENTS = frozenset(("dir", "locals", "super", "vars"))
# Releasing one of these deletes what it stands for, e.g. a folder on disk.
SELF_CLEANING = frozenset(
    (
        "NamedTemporaryFile",
        "QTemporaryDir",
        "QTemporaryFile",
        "SpooledTemporaryFile",
        "TemporaryDirectory",
        "TemporaryFile",
    )
)
# Calling one of these does the same at a moment that the code chooses.
CLEANERS = frozenset(("cleanup", "close"))
# These finish with their ``key`` before they return.
_KEY_READERS = frozenset(("max", "min", "sort", "sorted"))

# The analysis renumbers the lines so that each instruction tells its side.
_OUTSIDE, _INSIDE = 1, 2
_ENTER, _EXIT = "@enter", "@exit"
_NOTHING: _Names = frozenset()
_EVENTS = types.MappingProxyType({"LOAD": "read", "STORE": "write", "DELETE": "delete"})
_NO_FALLTHROUGH = ("JUMP", "RAISE", "RERAISE", "RETURN_CONST", "RETURN_VALUE")
_NEVER_RAISES = (
    "COPY",
    "JUMP",
    "LOAD_CONST",
    "LOAD_FAST",
    "NOP",
    "POP_",
    "PUSH_",
    "RETURN",
    "STORE_DEREF",
    "STORE_FAST",
    "SWAP",
)


class Refused(ValueError):
    """The lines cannot become a function, whatever goes in and comes out."""


class Unsupported(Refused):
    """The advice may be right, but nothing here knows how to carry it out."""


class Early(typing.NamedTuple):
    """How the caller learns whether to return what the helper gives back."""

    result: str
    # Without a flag, the result itself says so by not being ``None``.
    flag: str | None

    @classmethod
    def parse(cls, report: cli_report.EarlyReport) -> "Early":
        """Read the ``early_result`` field of ``--json``."""
        return cls(report["result"], report.get("flag"))

    def get_targets(self) -> tuple[str, ...]:
        """List the names that take what the helper gives back."""
        return (self.flag, self.result) if self.flag else (self.result,)

    def write_test(self) -> ast.If:
        """Write the statement after the call."""
        result = ast.Name(self.result, ast.Load())
        test: ast.expr = (
            ast.Name(self.flag, ast.Load())
            if self.flag
            else ast.Compare(result, [ast.IsNot()], [ast.Constant(None)])
        )

        return ast.If(test, [ast.Return(result)], [])


class _AddFlag(ast.NodeTransformer):
    """Say with each value that it is one to return."""

    def visit_Return(self, node: ast.Return) -> ast.Return:
        """Put ``True`` in front of the value."""
        value = node.value or ast.Constant(None, kind=ADDED)
        node.value = ast.Tuple([ast.Constant(True), value], ast.Load())

        return node

    def _skip(self, node: ast.stmt) -> ast.stmt:
        return node

    visit_FunctionDef = visit_AsyncFunctionDef = visit_ClassDef = _skip


class Reorder(typing.NamedTuple):
    """One statement that goes to the edge of a range before the rest moves."""

    start: int
    end: int
    goes_before: bool
    # Whether wanna-split promises that nobody can tell.
    is_proven: bool

    @classmethod
    def parse(cls, report: cli_report.ReorderReport) -> "Reorder":
        """Read the ``reorder`` field of ``--json``."""
        return cls(
            report["start"],
            report["end"],
            report["to"] == "before",
            report["safety"] == "proven safe",
        )


class Operation(typing.NamedTuple):
    """One suggestion. ``children`` are suggestions for lines inside of it."""

    start: int
    end: int
    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    children: tuple["Operation", ...] = ()
    # The field of the report that asks for more than a plain call.
    advice: str = ""
    early: Early | None = None
    reorder: Reorder | None = None

    @classmethod
    def parse(cls, report: cli_report.OperationReport) -> "Operation":
        """Read one operation of ``--json`` and ignore the fields it adds."""
        return cls(
            report["start"],
            report["end"],
            tuple(report["inputs"]),
            tuple(report["outputs"]),
            tuple(map(cls.parse, report.get("children", ()))),
            next((name for name in _ADVICE if report.get(name)), ""),
            Early.parse(report["early_result"]) if "early_result" in report else None,
            Reorder.parse(report["reorder"]) if "reorder" in report else None,
        )

    def flatten(self) -> tuple["Operation", ...]:
        """List this operation and everything inside of it."""
        return (self, *(item for child in self.children for item in child.flatten()))

    def __str__(self) -> str:
        """Write the operation the way that wanna-split does."""
        outputs = ", ".join(self.outputs) or "nothing"

        gap = f" except {self.reorder.start}" if self.reorder else ""

        return f"{self.start}-{self.end}{gap} ({', '.join(self.inputs)}) -> {outputs}"


class Problem(typing.NamedTuple):
    """Something wrong with an interface. A harmless one is only untidy."""

    harmful: bool
    text: str


class Interface(typing.NamedTuple):
    """What has to cross the edge of a range. ``finishes`` means it returns."""

    inputs: tuple[str, ...]
    outputs: tuple[str, ...]
    finishes: bool


class Rewrite(typing.NamedTuple):
    """A function before and after its ranges moved, without its surroundings."""

    original: _Function
    caller: _Function
    helpers: tuple[_Function, ...]
    # What the original runs in the ranges, apart from any nested function.
    moved: tuple[ast.stmt, ...]
    # The last statement of each range that lets the function carry on.
    ends: tuple[ast.stmt, ...]


class _Place(typing.NamedTuple):
    """Consecutive statements of one block, which can be edited in place."""

    block: list[ast.stmt]
    first: int
    stop: int

    @property
    def statements(self) -> list[ast.stmt]:
        return self.block[self.first : self.stop]


class _Step(typing.NamedTuple):
    """One thing that an instruction does to a local, and where it leads."""

    inside: bool | None
    event: str
    name: str
    following: tuple[int, ...]
    handlers: tuple[int, ...]


class _Paths(typing.NamedTuple):
    """What every path through a function does with the locals of a range."""

    # Bound on some path, and on all paths, when the range starts.
    maybe_bound: _Names
    bound: _Names
    # Read before the range itself has set them.
    exposed: _Names
    # Set or deleted by the range and still wanted by the code after it.
    changed: _Names
    deleted: _Names
    # The same, but for code that runs after an error or an early return.
    lost: _Names
    # Shared with a nested function that would see another variable.
    shared: _Names
    # Whether some path runs off the end, and whether only a return follows it.
    falls_through: bool
    is_last: bool
    steps: tuple[_Step, ...]


# Finding the lines


class _Simplify(ast.NodeTransformer):
    """Rewrite code that Python compiles in a way that hides a plain variable.

    The result is only good for asking where values go. A comprehension gets
    variables of its own, because Python 3.12 and later save and restore the
    function's variable of that name. A generator or a sort key that is used up
    right away becomes a comprehension too. A ``with`` becomes its own body, so
    that Python does not expect it to hide an error.
    """

    def __init__(self) -> None:
        self._numbers = itertools.count()

    def _rename(self, node: "_Comprehension") -> ast.AST:
        self.generic_visit(node)
        number = next(self._numbers)
        names = {
            item.id: f"{item.id}@{number}"
            for generator in node.generators
            for item in ast.walk(generator.target)
            if isinstance(item, ast.Name)
        }
        # The first iterable is evaluated before the variables exist.
        first = node.generators[0].iter
        node.generators[0].iter = ast.Constant(None)

        for item in ast.walk(node):
            if isinstance(item, ast.Name):
                item.id = names.get(item.id, item.id)
            elif isinstance(item, ast.arg):
                item.arg = names.get(item.arg, item.arg)

        node.generators[0].iter = first

        return node

    visit_ListComp = visit_SetComp = visit_DictComp = visit_GeneratorExp = _rename

    def visit_Call(self, node: ast.Call) -> ast.AST:
        """Treat a generator or key as done when the call that gets it is."""
        node.args = [
            ast.copy_location(ast.ListComp(item.elt, item.generators), item)
            if isinstance(item, ast.GeneratorExp)
            else item
            for item in node.args
        ]

        if _called_name(node) in _KEY_READERS:
            for keyword in node.keywords:
                if isinstance(keyword.value, ast.Lambda):
                    keyword.value = ast.copy_location(
                        _open_lambda(keyword.value), keyword.value
                    )

        return self.generic_visit(node)

    def visit_With(self, node: ast.With) -> ast.stmt:
        """Let errors pass, unless the name of the manager says otherwise."""
        self.generic_visit(node)
        managers = " ".join(ast.unparse(item.context_expr) for item in node.items)

        if "suppress" in managers or "raises" in managers:
            return node

        entered = [
            ast.Assign([item.optional_vars], item.context_expr)
            if item.optional_vars
            else ast.Expr(item.context_expr)
            for item in node.items
        ]
        body = ast.If(ast.Constant(True), entered + node.body, [])

        return ast.copy_location(body, node)


class _Mangle(ast.NodeTransformer):
    """Spell ``__name`` the way its class does, now that the code has left it."""

    def __init__(self, owner: str) -> None:
        self._prefix = f"_{owner.lstrip('_')}" if owner.strip("_") else ""

    def _spell(self, name: str) -> str:
        is_private = name.startswith("__") and not name.endswith("__")

        return self._prefix + name if is_private and "." not in name else name

    def visit_Name(self, node: ast.Name) -> ast.Name:
        """Rename a variable."""
        node.id = self._spell(node.id)

        return node

    def visit_arg(self, node: ast.arg) -> ast.arg:
        """Rename a parameter."""
        node.arg = self._spell(node.arg)

        return node

    def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
        """Rename an attribute of any object, just like Python does."""
        node.attr = self._spell(node.attr)

        return self.generic_visit(node)


class Suggestion(typing.NamedTuple):
    """One complete plan for a function, out of several alternatives."""

    path: pathlib.Path
    function: str
    operations: tuple[Operation, ...]


def _blocks(node: ast.AST) -> collections.abc.Iterator[list[ast.stmt]]:
    """Find each block that belongs to ``node``, but not to a nested function."""
    for _, value in ast.iter_fields(node):
        if not isinstance(value, list):
            continue

        if value and isinstance(value[0], ast.stmt):
            yield value

        for item in value:
            if isinstance(item, ast.AST) and not isinstance(item, _SCOPES):
                yield from _blocks(item)


def _first_line(node: ast.stmt) -> int:
    decorators = getattr(node, "decorator_list", ())

    return min((node.lineno, *(item.lineno for item in decorators)))


def _end_line(node: ast.stmt | ast.expr) -> int:
    """Read the last line, which every parsed statement and expression has."""
    return typing.cast("int", node.end_lineno)


def _has_own_lines(statements: list[ast.stmt], lines: tuple[str, ...]) -> bool:
    """Check that no other code shares the first or the last line."""
    first, last = statements[0], statements[-1]
    start = lines[_first_line(first) - 1].encode()
    end_line = _end_line(last)
    after = lines[end_line - 1].encode()[last.end_col_offset :].strip()
    is_indented = _first_line(first) != first.lineno or not (
        start[: first.col_offset].strip()
    )
    is_elif = isinstance(first, ast.If) and start.lstrip().startswith(b"elif")

    return is_indented and not is_elif and (not after or after.startswith(b"#"))


def _find_place(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> _Place:
    """Match a range of lines to statements, or say that it cuts one in half."""
    for block in _blocks(function):
        starts = tuple(map(_first_line, block))
        ends = tuple(map(_end_line, block))

        if operation.start in starts and operation.end in ends:
            place = _Place(
                block,
                starts.index(operation.start),
                len(ends) - ends[::-1].index(operation.end),
            )

            if place.statements and _has_own_lines(place.statements, lines):
                return place

    raise Refused(
        f"Lines {operation.start}-{operation.end} are not whole statements of one block"
    )


def _find_function(
    tree: ast.Module, name: str, line: int
) -> tuple[_Function, tuple[ast.AST, ...]]:
    """Find a function by the dotted name that wanna-split gives it, and its parents.

    A name can be defined twice, so the line decides between them.
    """

    def search(
        node: ast.AST, parents: tuple[ast.AST, ...]
    ) -> collections.abc.Iterator[tuple[_Function, tuple[ast.AST, ...]]]:
        for child in ast.iter_child_nodes(node):
            if not isinstance(child, (*_FUNCTIONS, ast.ClassDef)):
                yield from search(child, parents)

                continue

            path = ".".join(
                typing.cast("ast.ClassDef", item).name for item in (*parents[1:], child)
            )
            is_match = path == name and child.lineno <= line <= _end_line(child)

            if is_match and isinstance(child, _FUNCTIONS):
                yield child, parents

            yield from search(child, (*parents, child))

    found = next(search(tree, (tree,)), None)

    if found is None:
        raise Refused(f"There is no function {name!r} around line {line}")

    return found


# Advice that asks for more than a plain call


def _get_last_store(place: _Place) -> ast.Assign:
    store = place.statements[-1]

    if not isinstance(store, ast.Assign) or len(store.targets) != 1:
        raise Refused("The range does not end with an assignment")

    return store


def _keep_store(place: _Place) -> None:
    """Split ``a[b] = c`` in two, so that only ``c`` has to move."""
    store = _get_last_store(place)
    value = ast.Assign([ast.Name(RESULT, ast.Store())], store.value)
    target = ast.Assign(store.targets, ast.Name(RESULT, ast.Load()))
    # Without a line of its own, the store is never a part of the range.
    target.lineno, target.col_offset = 1, 0
    target.end_lineno, target.end_col_offset = 1, 0
    place.block[place.stop - 1 : place.stop] = [
        ast.copy_location(value, store),
        ast.fix_missing_locations(target),
    ]


def _start_with_none(place: _Place, name: str) -> None:
    """Give the helper the default that the caller has set before."""
    default = ast.Assign([ast.Name(name, ast.Store())], ast.Constant(None), ADDED)
    place.block.insert(place.first, ast.copy_location(default, place.statements[0]))


def _apply_advice(
    original: _Function, operations: tuple[Operation, ...], lines: tuple[str, ...]
) -> tuple[_Function, tuple[Operation, ...]]:
    """Rewrite the function until a plain call is enough. It does the same as before."""
    if not any(item.advice for outer in operations for item in outer.flatten()):
        return original, operations

    function = copy.deepcopy(original)

    def apply(operation: Operation) -> Operation:
        children = tuple(map(apply, operation.children))
        operation = operation._replace(children=children)

        if operation.advice == _ASSIGNMENT:
            _keep_store(_find_place(function, operation, lines))

            return operation._replace(outputs=(*operation.outputs, RESULT))

        if operation.advice == _FALLBACK:
            _start_with_none(
                _find_place(function, operation, lines), operation.outputs[0]
            )

        return operation

    return function, tuple(map(apply, operations))


# Moving a statement out of the way


def _find_neighbors(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> tuple[ast.stmt, tuple[ast.stmt, ...]]:
    """Get the statement that moves, and those of its range that it passes."""
    reorder = operation.reorder

    if reorder is None:
        raise ValueError(f"{operation} keeps every statement in place")

    place = _find_place(function, operation, lines)
    gap = _find_place(function, Operation(reorder.start, reorder.end, (), ()), lines)
    is_inside = place.first < gap.first < place.stop - 1

    if gap.block is not place.block or len(gap.statements) != 1 or not is_inside:
        raise Refused(f"Line {reorder.start} is not one statement inside the range")

    if reorder.goes_before:
        passed = place.block[place.first : gap.first]
    else:
        passed = place.block[gap.stop : place.stop]

    return gap.statements[0], tuple(passed)


def _apply_moves(
    function: _Function, operations: tuple[Operation, ...], lines: tuple[str, ...]
) -> None:
    """Move each statement that is in the way. It keeps its line number."""
    for operation in itertools.chain.from_iterable(
        item.flatten() for item in operations
    ):
        if operation.reorder is None:
            continue

        statement, _ = _find_neighbors(function, operation, lines)
        place = _find_place(function, operation, lines)
        place.block.remove(statement)
        index = place.first if operation.reorder.goes_before else place.stop - 1
        place.block.insert(index, statement)


def _is_inert(value: ast.expr | None) -> bool:
    """Check that an expression runs no code of anybody else and cannot fail."""
    if isinstance(value, (ast.List, ast.Tuple)):
        return all(map(_is_inert, value.elts))

    if isinstance(value, (ast.Set, ast.Dict)):
        # Any other key or member could have a ``__hash__`` of its own.
        keys = value.elts if isinstance(value, ast.Set) else value.keys
        values = value.values if isinstance(value, ast.Dict) else []

        return all(isinstance(key, ast.Constant) for key in keys) and all(
            map(_is_inert, values)
        )

    if isinstance(value, ast.UnaryOp):
        return isinstance(value.operand, ast.Constant)

    return isinstance(value, (ast.Constant, ast.Name))


def _only_binds_names(statement: ast.stmt) -> bool:
    """Check for a plain assignment such as ``a = b = []`` or ``a, b = c, 1``."""
    targets: list[ast.expr]
    value: ast.expr | None

    if isinstance(statement, ast.AnnAssign):
        targets, value = [statement.target], statement.value
    elif isinstance(statement, ast.Assign):
        targets, value = statement.targets, statement.value
    else:
        return False

    def fits(target: ast.expr) -> bool:
        if isinstance(target, ast.Name):
            return True

        return (
            isinstance(target, ast.Tuple)
            and isinstance(value, ast.Tuple)
            and len(target.elts) == len(value.elts)
            and all(isinstance(item, ast.Name) for item in target.elts)
        )

    return all(map(fits, targets)) and _is_inert(value)


def _find_private(node: ast.AST, bound: _Names) -> _Names:
    """Find the names that only exist inside of a nested scope."""
    if isinstance(node, _Comprehension):
        # A ``:=`` in there belongs to the function.
        return _find_bound(
            item
            for generator in node.generators
            for item in ast.walk(generator.target)
        )

    if not isinstance(node, _SCOPES):
        return _NOTHING

    shared = {
        name
        for item in ast.walk(node)
        if isinstance(item, (ast.Global, ast.Nonlocal))
        for name in item.names
    }
    parameters = (
        frozenset()
        if isinstance(node, ast.ClassDef)
        else frozenset(
            item.arg for item in ast.walk(node.args) if isinstance(item, ast.arg)
        )
    )

    return (bound | parameters) - shared


def _find_outer_parts(node: ast.AST) -> tuple[ast.AST, ...]:
    """List what a nested scope reads before its own names exist."""
    if isinstance(node, _Comprehension):
        return (node.generators[0].iter,)

    if isinstance(node, ast.ClassDef):
        return (*node.decorator_list, *node.bases, *node.keywords)

    if isinstance(node, (*_FUNCTIONS, ast.Lambda)):
        return (
            *getattr(node, "decorator_list", ()),
            *node.args.defaults,
            *filter(None, node.args.kw_defaults),
        )

    return ()


def _find_visible(nodes: collections.abc.Iterable[ast.AST]) -> tuple[_Names, _Names]:
    """Find the names of the function that some code sets, and all it mentions."""
    bound, mentioned = _NOTHING, _NOTHING

    for node in nodes:
        inner_bound, inner_mentioned = _find_visible(ast.iter_child_nodes(node))
        private = _find_private(node, inner_bound)
        own = _find_bound((node,))
        _, outer = _find_visible(_find_outer_parts(node))
        names = frozenset((node.id,)) if isinstance(node, ast.Name) else _NOTHING
        bound |= (inner_bound - private) | own
        mentioned |= (inner_mentioned - private) | outer | own | names

    return bound, mentioned


def _find_contested(statement: ast.stmt, passed: tuple[ast.stmt, ...]) -> _Names:
    """Find the names that one side sets and the other one mentions."""
    bound, mentioned = _find_visible((statement,))
    others_bound, others_mentioned = _find_visible(passed)

    return (bound & others_mentioned) | (others_bound & mentioned)


def _question_move(
    statement: ast.stmt, passed: tuple[ast.stmt, ...], *, is_proven: bool
) -> collections.abc.Iterator[str]:
    """Explain why a statement cannot pass its neighbors, or not for certain."""
    shared = _find_contested(statement, passed)

    if shared:
        yield f"cannot pass code that shares {_list(shared)}"

    if is_proven and not _only_binds_names(statement):
        yield "is not proven safe, it can run other code"


def _find_move_problems(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> tuple[Problem, ...]:
    """Check the statement that leaves a range first.

    wanna-split decides the same from its own trace of the function. This only
    compares names, so that a mistake in one should not hide in the other.
    """
    statement, passed = _find_neighbors(function, operation, lines)
    is_proven = operation.reorder is not None and operation.reorder.is_proven

    return tuple(
        Problem(True, f"line {statement.lineno} {text}")
        for text in _question_move(statement, passed, is_proven=is_proven)
    )


# Reasons that rule out any interface


def _own_nodes(node: ast.AST) -> collections.abc.Iterator[ast.AST]:
    """Walk everything that runs as part of ``node`` and not in a scope of its own."""
    yield node

    if not isinstance(node, _SCOPES):
        for child in ast.iter_child_nodes(node):
            yield from _own_nodes(child)


def _leaves_loop(node: ast.AST) -> bool:
    """Check for a ``break`` or ``continue`` that belongs to a loop around ``node``."""
    if isinstance(node, _SCOPES):
        return False

    if isinstance(node, _LOOPS):
        # The ``else`` of a loop is no longer part of that loop.
        return any(map(_leaves_loop, node.orelse))

    return isinstance(node, (ast.Break, ast.Continue)) or any(
        map(_leaves_loop, ast.iter_child_nodes(node))
    )


def _returns(statements: list[ast.stmt]) -> bool:
    return any(
        isinstance(node, ast.Return)
        for statement in statements
        for node in _own_nodes(statement)
    )


def _check_movable(
    function: _Function, statements: list[ast.stmt], advice: str = ""
) -> None:
    """Refuse code that means something else, or nothing, in another function."""
    if advice in _UNSUPPORTED:
        raise Unsupported(f"Nothing here can carry out {advice}")

    if any(map(_leaves_loop, statements)):
        raise Refused("A break or continue leaves its loop behind")

    nodes = tuple(node for item in statements for node in _own_nodes(item))
    suspensions = _WAITS if advice == _YIELD_FROM else _SUSPENSIONS

    if any(isinstance(node, suspensions) for node in nodes):
        raise Refused("A yield or await suspends the original function")

    declared = {
        name
        for node in _own_nodes_of_body(function)
        if isinstance(node, (ast.Global, ast.Nonlocal))
        for name in node.names
    }

    if declared & _find_bound(nodes):
        names = _list(declared & _find_bound(nodes))

        raise Refused(f"The range sets the global or nonlocal {names}")

    split = _find_divided(function, statements) - declared

    if split:
        raise Refused(f"A nested function sets {_list(split)}, which both sides use")


def _find_divided(function: _Function, statements: list[ast.stmt]) -> _Names:
    """Find names that a nested function sets and that both sides of a range use."""
    borrowed = {
        name
        for node in ast.walk(function)
        if isinstance(node, ast.Nonlocal)
        for name in node.names
    }
    inside = {id(node) for item in statements for node in ast.walk(item)}
    sides = {
        (node.id, id(node) in inside)
        for node in ast.walk(function)
        if isinstance(node, ast.Name) and node.id in borrowed
    }

    return frozenset(name for name, is_in in sides if (name, not is_in) in sides)


def _find_bound(nodes: collections.abc.Iterable[ast.AST]) -> _Names:
    """Collect the names that these nodes set or delete, in any of the ways."""
    bound: set[str | None] = set()

    for node in nodes:
        if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
            bound.add(node.id)
        elif isinstance(node, ast.alias):
            bound.add(node.asname or node.name.partition(".")[0])
        elif isinstance(node, ast.MatchMapping):
            bound.add(node.rest)
        elif isinstance(node, _NAMED):
            bound.add(node.name)

    return frozenset(filter(None, bound))


def _walk_live(
    node: ast.AST, skipped: tuple[type[ast.AST], ...] = ()
) -> collections.abc.Iterator[ast.AST]:
    """Walk ``node`` without what follows a ``return`` or the like in its block.

    The inside of a ``skipped`` node is left out as well.
    """
    yield node

    if isinstance(node, skipped):
        return

    for _, value in ast.iter_fields(node):
        for child in value if isinstance(value, list) else (value,):
            if isinstance(child, ast.AST):
                yield from _walk_live(child, skipped)

            if isinstance(child, _ENDINGS):
                break


def _own_nodes_of_body(function: _Function) -> collections.abc.Iterator[ast.AST]:
    return itertools.chain.from_iterable(map(_own_nodes, function.body))


def _is_builtin_call(node: ast.Call) -> bool:
    """Tell ``exec(code)`` and ``builtins.exec(code)`` from a method, ``app.exec()``."""
    function = node.func

    return isinstance(function, ast.Name) or (
        isinstance(function, ast.Attribute)
        and isinstance(function.value, ast.Name)
        and function.value.id == "builtins"
    )


def _walk_methods(
    node: ast.AST, in_class: bool = False
) -> collections.abc.Iterator[tuple[ast.AST, bool]]:
    """Walk ``node`` and tell which parts sit in the body of a class inside of it."""
    yield node, in_class
    body = node.body if isinstance(node, ast.ClassDef) else ()

    for child in ast.iter_child_nodes(node):
        yield from _walk_methods(child, in_class or child in body)


def _find_frame_readers(statements: list[ast.stmt]) -> _Names:
    """Find calls whose result depends on the function that they are made from."""
    found = set()

    for node, in_class in itertools.chain.from_iterable(map(_walk_methods, statements)):
        if not isinstance(node, ast.Call):
            continue

        name = _called_name(node)
        is_bare = not node.args and not node.keywords
        reads_frame = name in _FRAME_READERS or (
            _is_builtin_call(node)
            and (
                name in _BUILTIN_FRAME_READERS
                or (is_bare and name in _FRAME_READERS_WITHOUT_ARGUMENTS)
            )
        )

        # A class takes its own ``super()`` along.
        if reads_frame and not (name == "super" and in_class):
            found.add(name)

        found.update(item.arg for item in node.keywords if item.arg == "stacklevel")

        # Another function with this name can take anything.
        if ast.unparse(node.func) == "warnings.warn" and len(node.args) > 2:
            found.add("stacklevel")

    return frozenset(found)


def _called_name(node: ast.Call) -> str:
    return getattr(node.func, "id", None) or getattr(node.func, "attr", "")


# Objects that clean up after themselves


def _list_results(value: ast.expr | None) -> collections.abc.Iterator[ast.expr]:
    """Find every expression that could provide the value, e.g. both of ``a or b``."""
    if isinstance(value, ast.IfExp):
        yield from _list_results(value.body)

        yield from _list_results(value.orelse)
    elif isinstance(value, ast.BoolOp):
        yield from itertools.chain.from_iterable(map(_list_results, value.values))
    elif isinstance(value, ast.NamedExpr):
        yield from _list_results(value.value)
    elif value:
        yield value


def _list_assignments(
    nodes: tuple[ast.AST, ...],
) -> collections.abc.Iterator[tuple[str, ast.expr]]:
    """Pair each variable with the expressions that are assigned to it."""
    for node in nodes:
        if not isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            continue

        targets = node.targets if isinstance(node, ast.Assign) else [node.target]

        for target, value in itertools.product(targets, _list_results(node.value)):
            if isinstance(target, ast.Name):
                yield target.id, value


def _find_aliases(pairs: tuple[tuple[str, ast.expr], ...], name: str) -> _Names:
    """Find every variable that may hold the same object as ``name``."""
    aliases = {name}

    for _ in pairs:
        aliases |= {
            other
            for other, value in pairs
            if isinstance(value, ast.Name) and value.id in aliases
        }

    return frozenset(aliases)


def _is_plain_assignment(node: ast.AST | None) -> bool:
    """Check for ``a = b``, which only gives an object another name."""
    if isinstance(node, ast.Assign):
        return all(isinstance(target, ast.Name) for target in node.targets)

    return isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)


def _may_hand_on(node: ast.Name, parent: ast.AST | None) -> bool:
    """Check whether the use of a variable can end its object or hand it on.

    ``with folder:``, ``folder.cleanup()`` and ``del folder`` end it in both
    versions. Any use except ``folder.name`` can hand it on, such as
    ``add(folder)``. So can ``add(folder.cleanup)``, because a bound method holds
    its object.
    """
    is_read = isinstance(parent, ast.Attribute) and parent.attr not in CLEANERS

    return not (
        is_read or isinstance(node.ctx, ast.Store) or _is_plain_assignment(parent)
    )


def _find_kept(nodes: tuple[ast.AST, ...]) -> _Names:
    """Find variables whose object ends in the range or may outlive the helper."""
    parents = {child: node for node in nodes for child in ast.iter_child_nodes(node)}

    return frozenset(
        node.id
        for node in nodes
        if isinstance(node, ast.Name) and _may_hand_on(node, parents.get(node))
    )


def _cleans_up(call: ast.Call) -> bool:
    """Check for an object that cleans up, unless ``delete=False`` turns it off."""
    is_kept = any(
        item.arg == "delete"
        and isinstance(item.value, ast.Constant)
        and item.value.value is False
        for item in call.keywords
    )

    return _called_name(call) in SELF_CLEANING and not is_kept


def _find_released(statements: list[ast.stmt], outputs: _Names) -> _Names:
    """Find objects that a helper would clean up before the caller is done."""
    nodes = tuple(itertools.chain.from_iterable(map(_own_nodes, statements)))
    pairs = tuple(_list_assignments(nodes))
    alive = outputs | _find_kept(nodes)

    return frozenset(
        name
        for name, value in pairs
        if isinstance(value, ast.Call)
        and _cleans_up(value)
        and not _find_aliases(pairs, name) & alive
    )


# Following every path


def _open_lambda(node: ast.Lambda) -> ast.ListComp:
    """Read the same variables as a lambda, but without a function around them."""
    parameters = [item for item in ast.walk(node.args) if isinstance(item, ast.arg)]
    target = ast.Tuple(
        [ast.Name(item.arg, ast.Store()) for item in parameters], ast.Store()
    )
    defaults = [*node.args.defaults, *filter(None, node.args.kw_defaults)]
    source = ast.Tuple(defaults, ast.Load())

    return ast.ListComp(node.body, [ast.comprehension(target, source, [], 0)])


def _compile(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> types.CodeType:
    """Compile only the function, with a marker on both sides of the range."""
    function = _isolate(function)
    place = _find_place(function, operation, lines)
    moved = place.statements

    for node in ast.walk(function):
        _set_line(node, _OUTSIDE)

    for node in itertools.chain.from_iterable(map(ast.walk, moved)):
        _set_line(node, _INSIDE)

    enter, leave = (ast.Expr(ast.Name(name, ast.Load())) for name in (_ENTER, _EXIT))

    for node in ast.walk(enter):
        _set_line(node, _INSIDE)

    place.block[place.first : place.stop] = [enter, *moved, leave]
    module = ast.Module([_Simplify().visit(function)], [])
    code = compile(
        ast.fix_missing_locations(module),
        "<range>",
        "exec",
        dont_inherit=True,
        optimize=0,
    )

    return next(item for item in code.co_consts if isinstance(item, types.CodeType))


def _isolate(function: _Function) -> _Function:
    """Copy a function without the parts that need the code around it."""
    function = copy.deepcopy(function)
    function.decorator_list, function.returns = [], None

    for node in ast.walk(function.args):
        if isinstance(node, ast.arg):
            node.annotation = None

    blank = ast.Constant(None)
    function.args.defaults = [blank for _ in function.args.defaults]
    function.args.kw_defaults = [blank for _ in function.args.kw_defaults]

    for block in _blocks(function):
        for node in block:
            if isinstance(node, ast.AnnAssign):
                # Python never evaluates the annotations inside a function.
                node.annotation = blank

        block[:] = [
            ast.copy_location(ast.Global(node.names), node)
            if isinstance(node, ast.Nonlocal)
            else node
            for node in block
        ]

    return function


def _set_line(node: ast.AST, line: int) -> None:
    if "lineno" in node._attributes:
        located = typing.cast("ast.stmt", node)
        located.lineno = located.end_lineno = line
        located.col_offset = located.end_col_offset = 0


def _read_events(
    operation: str, argument: object, code: types.CodeType
) -> tuple[tuple[str, str], ...]:
    """Split e.g. ``STORE_FAST_LOAD_FAST`` into a write and a read, in order.

    ``EXTENDED_ARG`` belongs to the instruction after it. Large functions need
    one in front of a marker, where it would look like another way out.
    """
    if operation == "EXTENDED_ARG":
        return ()

    if operation == "LOAD_GLOBAL" and argument in (_ENTER, _EXIT):
        return ((str(argument), ""),)

    if "_FAST" not in operation and "_DEREF" not in operation:
        return (("", ""),)

    names = typing.cast(
        "tuple[str, ...]", argument if isinstance(argument, tuple) else (argument,)
    )

    return _read_names(operation, names, code) or (("", ""),)


def _read_names(
    operation: str, names: tuple[str, ...], code: types.CodeType
) -> tuple[tuple[str, str], ...]:
    """Say what an instruction does to each of its local variables."""
    verbs = tuple(word for word in operation.split("_") if word in _EVENTS)
    events: list[tuple[str, str]] = []

    for verb, local in zip(verbs, names, strict=True):
        if "@" in local or local in code.co_freevars:
            continue

        if verb == "DELETE":
            events.append(("read", local))

        is_capture = operation == "LOAD_FAST" and local in code.co_cellvars
        events.append(("capture" if is_capture else _EVENTS[verb], local))

    return tuple(events)


def _trace(code: types.CodeType) -> tuple[_Step, ...]:
    """List what happens to each local, with the ways to go on from there."""
    bytecode = dis.Bytecode(code)
    instructions = tuple(bytecode)
    events = tuple(
        _read_events(item.opname, item.argval, code) for item in instructions
    )
    positions = tuple(itertools.accumulate(map(len, events), initial=0))
    starts = {
        item.offset: position
        for item, position in zip(instructions, positions, strict=False)
    }
    steps: list[_Step] = []

    for index, (item, group) in enumerate(zip(instructions, events, strict=True)):
        following = []

        if not item.opname.startswith(_NO_FALLTHROUGH):
            following.append(positions[index + 1])

        if item.opcode in dis.hasjrel or item.opcode in dis.hasjabs:
            following.append(starts[item.argval])

        is_quiet = item.opname.startswith(_NEVER_RAISES) and "CHECK" not in item.opname
        is_quiet = is_quiet or group[:1] in (((_ENTER, ""),), ((_EXIT, ""),))
        handlers = tuple(
            starts[entry.target]
            # The attribute exists since Python 3.11 but typeshed omits it.
            for entry in getattr(bytecode, "exception_entries")  # noqa: B009
            if entry.start <= item.offset < entry.end and not is_quiet
        )
        line = item.positions.lineno if item.positions else None
        side = None if line is None else line == _INSIDE

        for number, (event, name) in enumerate(group, start=1):
            is_last = number == len(group)
            onward = tuple(following) if is_last else (len(steps) + 1,)
            steps.append(_Step(side, event, name, onward, handlers))

    return _fill_sides(_join_copies(tuple(steps)))


def _find_copies(steps: tuple[_Step, ...], first: dict[str, int]) -> dict[int, int]:
    """Map each repeated step to the first one."""
    copies: dict[int, int] = {}

    for index, step in enumerate(steps):
        if step.event in (_ENTER, _EXIT):
            copies[index] = first.setdefault(step.event, index)

    return copies


def _number_copies(steps: tuple[_Step, ...]) -> dict[int, int]:
    """Point every repeated enter or exit step at its first copy."""
    first: dict[str, int] = {}
    copies = _find_copies(steps, first)

    return copies


def _join_copies(steps: tuple[_Step, ...]) -> tuple[_Step, ...]:
    """Lead every path to one marker. Python repeats a short end of a function."""
    copies = _number_copies(steps)

    return tuple(
        step._replace(
            following=tuple(copies.get(target, target) for target in step.following)
        )
        for step in steps
    )


def _spread_sides(
    steps: tuple[_Step, ...], sources: dict[int, list[int]]
) -> list[bool | None]:
    """Carry known sides forward to the unmarked steps."""
    sides = [step.inside for step in steps]
    waiting = [index for index, side in enumerate(sides) if side is None]

    for _ in range(len(waiting)):
        for index in waiting:
            known = {sides[source] for source in sources[index]} - {None}

            if sides[index] is None and known:
                sides[index] = known == {True}

    return sides


def _find_sources(
    steps: tuple[_Step, ...],
) -> dict[int, list[int]]:
    """List the steps that lead to each step."""
    sources = collections.defaultdict(list)

    for index, step in enumerate(steps):
        for target in (*step.following, *step.handlers):
            sources[target].append(index)

    return sources


def _find_sides(steps: tuple[_Step, ...]) -> list[bool | None]:
    """Infer the side of each unmarked step from the steps that lead to it."""
    sources = _find_sources(steps)

    sides = _spread_sides(steps, sources)

    return sides


def _fill_sides(steps: tuple[_Step, ...]) -> tuple[_Step, ...]:
    """Python adds cleanup that has no line. Put it with the code it follows."""
    sides = _find_sides(steps)

    return tuple(
        step._replace(inside=bool(side))
        for step, side in zip(steps, sides, strict=True)
    )


def _bind(names: _Names, step: _Step) -> _Names:
    """Update the names that have a value."""
    if step.event == "write":
        return names | {step.name}

    return names - {step.name} if step.event == "delete" else names


def _record(events: _Events, step: _Step) -> _Events:
    """Remember the last thing that happened to each local."""
    if step.event not in ("write", "delete"):
        return events

    kept = {(event, name) for event, name in events if name != step.name}

    return frozenset(kept | {(step.event, step.name)})


def _follow(
    steps: tuple[_Step, ...],
    start: int,
    initial: frozenset[_Item],
    update: collections.abc.Callable[[frozenset[_Item], _Step], frozenset[_Item]],
    merge: collections.abc.Callable[
        [frozenset[_Item], frozenset[_Item]], frozenset[_Item]
    ],
    within: collections.abc.Callable[[int], bool] = lambda _: True,
) -> dict[int, frozenset[_Item]]:
    """Carry a set along every path. Paths that meet are combined by ``merge``.

    An error interrupts a step, so a handler sees the set from before it. The
    result also has the first steps past the ones that ``within`` accepts.
    """
    states = {start: initial}
    waiting = [start]

    while waiting:
        index = waiting.pop()

        if not within(index):
            continue

        step = steps[index]
        after = update(states[index], step)
        targets = [(target, after) for target in step.following]
        targets.extend((target, states[index]) for target in step.handlers)

        for target, state in targets:
            old = states.get(target)
            new = state if old is None else merge(old, state)

            if new != old:
                states[target] = new
                waiting.append(target)

    return states


def _find_wanted(
    steps: tuple[_Step, ...],
    within: collections.abc.Callable[[int], bool] = lambda _: True,
) -> tuple[_Names, ...]:
    """Find the locals that some path reads after each step, before any write."""
    wanted = [_NOTHING] * len(steps)
    changed = True

    while changed:
        changed = False

        for index in range(len(steps) - 1, -1, -1):
            if not within(index):
                continue

            step = steps[index]
            names = _NOTHING.union(*(wanted[target] for target in step.following))

            if step.event in ("write", "delete"):
                names -= {step.name}
            elif step.event in ("read", "capture"):
                names |= {step.name}

            names = names.union(*(wanted[target] for target in step.handlers))
            changed = changed or names != wanted[index]
            wanted[index] = names

    return tuple(wanted)


def _reach(
    steps: tuple[_Step, ...], starts: collections.abc.Iterable[int]
) -> frozenset[int]:
    """Find every step that can run after one of ``starts``."""
    found = set()
    waiting = [
        target
        for index in starts
        for target in (*steps[index].following, *steps[index].handlers)
    ]

    while waiting:
        index = waiting.pop()

        if index not in found:
            found.add(index)
            waiting.extend((*steps[index].following, *steps[index].handlers))

    return frozenset(found)


def _find_shared(steps: tuple[_Step, ...]) -> _Names:
    """Find variables of a nested function that change on the other side.

    A nested function sees every later change. After the split there are two
    variables, one in the caller and one in the helper, and it only sees one.
    """
    shared: set[str] = set()

    for index, step in enumerate(steps):
        if step.event != "capture":
            continue

        later = _reach(steps, (index,))

        if step.inside:
            later = _reach(steps, (item for item in later if not steps[item].inside))

        shared.update(
            step.name
            for item in later
            if steps[item].event == "write"
            and steps[item].name == step.name
            and (step.inside or steps[item].inside)
        )

    return frozenset(shared)


def _only_returns(steps: tuple[_Step, ...], code: types.CodeType, start: int) -> bool:
    """Check that nothing is left to do except to return ``None``."""
    # Steps leave out what an instruction returns, so look at the code itself.
    instructions = tuple(dis.get_instructions(code))
    offsets = {item.offset: index for index, item in enumerate(instructions)}
    marker = next(
        index for index, item in enumerate(instructions) if item.argval == _EXIT
    )
    index = marker + 1

    for _ in range(len(steps)):
        item = instructions[index]

        if item.opname in ("RETURN_CONST", "LOAD_CONST"):
            return item.argval is None and (
                item.opname == "RETURN_CONST"
                or instructions[index + 1].opname == "RETURN_VALUE"
            )

        if item.opname.startswith("JUMP"):
            index = offsets[item.argval]
        elif item.opname in ("EXTENDED_ARG", "NOP", "POP_TOP"):
            index += 1
        else:
            return False

    return False


def _find_event(steps: tuple[_Step, ...], event: str) -> int | None:
    return next((i for i, step in enumerate(steps) if step.event == event), None)


def _study(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> _Paths | None:
    """Follow every path. ``None`` means that no path gets to the range."""
    code = _compile(function, operation, lines)
    steps = _trace(code)
    enter, leave = _find_event(steps, _ENTER), _find_event(steps, _EXIT)

    if enter is None:
        return None

    parameters = frozenset(code.co_varnames[: _count_parameters(code)])
    union, both = frozenset.union, frozenset.intersection

    def is_moved(index: int) -> bool:
        return bool(steps[index].inside)

    nothing: _Events = frozenset()
    changes = _follow(steps, enter, nothing, _record, frozenset.union, is_moved)
    wanted = _find_wanted(steps)
    lost = {
        name
        for index, events in changes.items()
        if index != leave and not is_moved(index)
        for _, name in events
        if name in wanted[index]
    }
    at_end = {
        event: frozenset(
            name
            for kind, name in changes.get(typing.cast("int", leave), nothing)
            if kind == event and name in wanted[typing.cast("int", leave)]
        )
        for event in ("write", "delete")
    }

    return _Paths(
        _follow(steps, 0, parameters, _bind, union)[enter],
        _follow(steps, 0, parameters, _bind, both)[enter],
        _find_wanted(steps, is_moved)[enter],
        at_end["write"],
        at_end["delete"],
        frozenset(lost),
        _find_shared(steps),
        leave is not None,
        leave is not None and _only_returns(steps, code, leave),
        steps,
    )


def _count_parameters(code: types.CodeType) -> int:
    has_rest = bool(code.co_flags & 0x04) + bool(code.co_flags & 0x08)

    return code.co_argcount + code.co_kwonlyargcount + has_rest


def _find_unset(paths: _Paths, inputs: _Names, outputs: _Names) -> _Names:
    """Find outputs that have no value on some path to the helper's end."""
    enter = _find_event(paths.steps, _ENTER)
    states = _follow(
        paths.steps,
        typing.cast("int", enter),
        inputs,
        _bind,
        frozenset.intersection,
        lambda index: bool(paths.steps[index].inside),
    )
    leave = _find_event(paths.steps, _EXIT)

    return outputs - states.get(typing.cast("int", leave), outputs)


def _finishes(
    statements: list[ast.stmt], paths: _Paths | None, early: Early | None = None
) -> bool:
    """Decide whether the caller returns whatever the helper does.

    A range that runs off its end also qualifies if the function ends there,
    because both then return ``None``. With ``early``, the caller decides.
    """
    if early or not _returns(statements):
        return False

    if not paths or not paths.falls_through or paths.is_last:
        return True

    raise Refused("The range returns on some paths and carries on along others")


# Checking an interface


def _list(names: collections.abc.Iterable[str]) -> str:
    return ", ".join(sorted(names))


def _inspect(
    function: _Function, operation: Operation, lines: tuple[str, ...]
) -> tuple[Problem, ...]:
    function, (operation,) = _apply_advice(function, (operation,), lines)
    place = _find_place(function, operation, lines)
    _check_movable(function, place.statements, operation.advice)
    problems = []

    def add(
        names: collections.abc.Iterable[str], text: str, harmful: bool = True
    ) -> None:
        problems.extend(
            [Problem(harmful, text.format(_list(names)))] if names else []
        )

    add(_find_frame_readers(place.statements), "{} depends on the calling function")
    paths = _study(function, operation, lines)
    is_last = _finishes(place.statements, paths, operation.early)

    if paths is None:
        return tuple(problems)

    inputs, outputs = frozenset(operation.inputs), frozenset(operation.outputs)
    changed = _NOTHING if is_last else paths.changed
    # An output that is only set on some paths has to start with its old value.
    kept = _find_unset(paths, _NOTHING, changed)
    needed = paths.exposed & paths.maybe_bound
    add(needed - inputs, "reads {}, which is not an input")
    add(inputs & (needed | kept) - paths.bound, "{} may have no value to pass in")
    add(changed - outputs, "sets {}, which is read later but is not an output")
    add(paths.deleted, "deletes {}, which is read later")
    add(_find_unset(paths, inputs, outputs), "{} may have no value to return")
    add(paths.lost, "sets {}, which is read after an error or an early return")
    add(paths.shared, "{} changes while a nested function shares it")

    if not is_last and not paths.is_last:
        released = _find_released(place.statements, outputs)
        add(released, "{} cleans up as soon as the helper returns")

    if is_last:
        add(outputs, "returns from the function but also has the output {}")

    add(inputs - needed - kept, "does not need the input {}", harmful=False)

    if not is_last:
        add(outputs - changed, "nothing reads the output {}", harmful=False)

    return tuple(problems)


def _find_problems(source: str, name: str, operation: Operation) -> tuple[Problem, ...]:
    """Explain what an extraction would break. An empty result means nothing.

    ``name`` is the dotted name that wanna-split reports. Lines that can never move,
    such as half of a statement, raise ``Refused``.
    """
    function, _ = _find_function(ast.parse(source), name, operation.start)
    lines = tuple(source.split("\n"))
    childless = operation._replace(children=())
    moves = _find_move_problems(function, operation, lines) if operation.reorder else ()
    _apply_moves(function, (childless,), lines)
    problems = (*moves, *_inspect(function, operation, lines))

    if any(problem.harmful for problem in problems):
        return problems

    # The first check followed the original. This one reads the new code.
    caller, helpers = _split(function, (childless,), lines)
    strays = _find_strays(function, (caller, *helpers))
    texts = (f"{item} would be looked up as a global" for item in sorted(strays))

    return (*problems, *(Problem(True, text) for text in texts))


def find_interface(source: str, name: str, start: int, end: int) -> Interface:
    """Work out the inputs and outputs of any range, without asking wanna-split.

    Raises ``Refused`` if no interface keeps the behavior.
    """
    function, _ = _find_function(ast.parse(source), name, start)
    lines = tuple(source.split("\n"))
    operation = Operation(start, end, (), ())
    place = _find_place(function, operation, lines)
    _check_movable(function, place.statements)
    paths = _study(function, operation, lines)
    is_last = _finishes(place.statements, paths)

    if paths is None:
        raise Refused("Nothing ever runs these lines")

    outputs = _NOTHING if is_last else paths.changed
    kept = _find_unset(paths, _NOTHING, outputs)
    inputs = (paths.exposed & paths.maybe_bound) | kept
    operation = Operation(start, end, tuple(sorted(inputs)), tuple(sorted(outputs)))
    problems = _inspect(function, operation, lines)

    if problems:
        raise Refused("; ".join(problem.text for problem in problems))

    return Interface(operation.inputs, operation.outputs, is_last)


def _find_strays(
    original: _Function, results: collections.abc.Iterable[_Function]
) -> _Names:
    """Find locals of the original that a new function takes for a global.

    A helper does so if nobody passes the name in. The caller does so if the
    helper kept the only assignment to itself. Code that never runs reads nothing.
    """

    def scan(function: _Function) -> symtable.SymbolTable:
        return symtable.symtable(ast.unparse(_isolate(function)), "<range>", "exec")

    def find_globals(table: symtable.SymbolTable) -> set[str]:
        own = {
            item.get_name()
            for item in table.get_symbols()
            if item.is_global() and not item.is_declared_global()
        }

        return own.union(*map(find_globals, table.get_children()))

    (table,) = scan(original).get_children()
    locals_ = {item.get_name() for item in table.get_symbols() if item.is_local()}
    known = find_globals(table)

    def find_read(function: _Function) -> set[str]:
        return {
            node.id for node in _walk_live(function) if isinstance(node, ast.Name)
        }

    return frozenset(
        name
        for result in results
        for child in scan(result).get_children()
        for name in find_globals(child) & find_read(result)
        if name in locals_ and name not in known
    )


# Writing the new program


def _name_helper(operation: Operation) -> str:
    return f"_lines_{operation.start}_{operation.end}"


def _write_call(
    operation: Operation, statements: list[ast.stmt], finishes: bool
) -> ast.stmt:
    """Write the line that takes the place of the range, at the same position."""
    arguments: list[ast.expr] = [
        ast.Name(name, ast.Load()) for name in operation.inputs
    ]
    call = ast.Call(ast.Name(_name_helper(operation), ast.Load()), arguments, [])
    statement: ast.stmt

    if operation.advice == _YIELD_FROM:
        statement = ast.Expr(ast.YieldFrom(call))
    elif finishes:
        statement = ast.Return(call)
    elif (
        targets := operation.early.get_targets()
        if operation.early
        else operation.outputs
    ):
        statement = ast.Assign([_pack(targets, ast.Store())], call)
    else:
        statement = ast.Expr(call)

    first, last = statements[0], statements[-1]
    statement.lineno, statement.col_offset = _first_line(first), first.col_offset
    statement.end_lineno, statement.end_col_offset = (
        last.end_lineno,
        last.end_col_offset,
    )

    return ast.fix_missing_locations(statement)


def _write_helper(operation: Operation, body: list[ast.stmt]) -> ast.FunctionDef:
    """Write a function with the statements of a range, and what it gives back."""
    if operation.outputs:
        body.append(ast.Return(_pack(operation.outputs, ast.Load())))

    if operation.early and operation.early.flag:
        body = [_AddFlag().visit(item) for item in body]
        nothing = ast.Tuple([ast.Constant(False), ast.Constant(None)], ast.Load())
        body.append(ast.Return(nothing))

    parameters = [ast.arg(name) for name in operation.inputs]
    helper = ast.FunctionDef(
        _name_helper(operation),
        ast.arguments([], parameters, None, [], [], None, []),
        body,
        [],
        type_params=[],
    )

    return ast.fix_missing_locations(helper)


def _copy_position(call: ast.stmt, test: ast.stmt) -> ast.stmt:
    """Put a statement where the call is, on the lines that it belongs to."""
    for node in ast.walk(test):
        ast.copy_location(node, call)

    return test


def _pack(names: tuple[str, ...], context: ast.expr_context) -> ast.expr:
    items: list[ast.expr] = [ast.Name(name, context) for name in names]

    return items[0] if len(items) == 1 else ast.Tuple(items, context)


def _split(
    original: _Function, operations: tuple[Operation, ...], lines: tuple[str, ...]
) -> tuple[_Function, tuple[_Function, ...]]:
    """Cut each range out of a copy of the function.

    Children go first. The call that replaces one keeps its line numbers, so the
    lines around it still match the range of the parent.
    """
    original, operations = _apply_advice(original, operations, lines)
    caller = copy.deepcopy(original)
    helpers = []

    def cut(operation: Operation) -> None:
        for child in operation.children:
            cut(child)

        # The original still has every line, so it decides how the range ends.
        whole = _find_place(original, operation, lines)
        _check_movable(original, whole.statements, operation.advice)
        paths = _study(original, operation, lines)
        finishes = _finishes(whole.statements, paths, operation.early)

        if finishes and operation.advice == _YIELD_FROM:
            raise Unsupported("A generator that also returns needs two statements")

        if (finishes or operation.early) and operation.outputs:
            raise Refused(f"A range that returns also has {_list(operation.outputs)}")

        place = _find_place(caller, operation, lines)
        body = place.statements

        call = _write_call(operation, place.statements, finishes)
        helpers.append(_write_helper(operation, body))
        tests = (operation.early.write_test(),) if operation.early else ()
        place.block[place.first : place.stop] = [
            call,
            *(_copy_position(call, test) for test in tests),
        ]

    for operation in operations:
        cut(operation)

    return caller, tuple(helpers)


def _list_live(
    statements: collections.abc.Iterable[ast.stmt],
) -> tuple[ast.stmt, ...]:
    """List what can run in some statements, apart from any nested function."""
    return tuple(
        node
        for statement in statements
        for node in _walk_live(statement, (*_FUNCTIONS, ast.Lambda))
        if isinstance(node, ast.stmt)
    )


def reorder(source: str, name: str, operation: Operation) -> Rewrite:
    """Move only the statement that is in the way, and no range into a helper."""
    function, _ = _find_function(ast.parse(source), name, operation.start)
    original = _isolate(function)
    lines = tuple(source.split("\n"))
    statement, passed = _find_neighbors(original, operation, lines)
    place = _find_place(original, operation, lines)
    caller = copy.deepcopy(original)
    _apply_moves(caller, (operation._replace(children=()),), lines)
    end = place.statements[-1]

    return Rewrite(
        original,
        caller,
        (),
        _list_live((statement, *passed)),
        () if _returns([end]) else (end,),
    )


def rewrite(source: str, name: str, operations: tuple[Operation, ...]) -> Rewrite:
    """Move ranges like ``extract``, but keep the trees and drop the surroundings.

    Decorators, defaults and annotations are gone, and a variable of a function
    around this one reads like a global. ``Refused`` says why lines cannot move.

    A statement that has to leave a range first has already done so in ``original``.
    ``reorder`` shows that step by itself.
    """
    function, _ = _find_function(ast.parse(source), name, operations[0].start)
    function = _isolate(function)
    lines = tuple(source.split("\n"))
    _apply_moves(function, operations, lines)
    caller, helpers = _split(function, operations, lines)
    ranges = tuple(
        _find_place(function, operation, lines).statements for operation in operations
    )
    moved = _list_live(itertools.chain.from_iterable(ranges))
    # A range with a ``return`` is the last thing that the function does.
    ends = tuple(item[-1] for item in ranges if not _returns(item))

    return Rewrite(function, caller, helpers, moved, ends)


def extract(source: str, name: str, operations: tuple[Operation, ...]) -> str:
    """Move each range of one function into a helper named after its lines.

    The interfaces are taken as they are, even if they are wrong, so that
    running the result can show it. Helpers go to the end of the module. If
    another function is around this one, they go in front of it instead, where
    they can still see its variables. ``Refused`` says why lines cannot move.
    """
    tree = ast.parse(source)
    function, parents = _find_function(tree, name, operations[0].start)
    _apply_moves(function, operations, tuple(source.split("\n")))
    caller, helpers = _split(function, operations, tuple(source.split("\n")))

    if isinstance(parents[-1], ast.ClassDef):
        helpers = tuple(map(_Mangle(parents[-1].name).visit, helpers))

    function.body = caller.body
    outer = [
        index for index, item in enumerate(parents) if isinstance(item, _FUNCTIONS)
    ]

    if not outer:
        tree.body.extend(helpers)

        return ast.unparse(tree) + "\n"

    path = (*parents, function)
    child = path[outer[-1] + 1]
    block = next(item for item in _blocks(path[outer[-1]]) if child in item)
    position = block.index(typing.cast("ast.stmt", child))
    block[position:position] = helpers

    return ast.unparse(tree) + "\n"


# Asking wanna-split


def find_program(name: str) -> str:
    """Accept a path or the name of an installed program.

    Windows does not start a relative path with slashes, such as
    ``target/release/wanna-split.exe``.
    """
    path = pathlib.Path(name)

    return str(path.resolve()) if path.is_file() else name


def suggest(
    command: tuple[str, ...], paths: collections.abc.Sequence[pathlib.Path]
) -> tuple[Suggestion, ...]:
    """Ask wanna-split about many files, with a handful of processes at a time."""

    def run(batch: collections.abc.Sequence[pathlib.Path]) -> list[cli_report.FileReport]:
        arguments = (*command, "--json", *map(str, batch))

        return cli_report.lint(arguments)

    batches = tuple(itertools.batched(paths, _BATCH))

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        reports = tuple(itertools.chain.from_iterable(pool.map(run, batches)))

    return tuple(
        Suggestion(path, finding["function"], tuple(map(Operation.parse, plan)))
        for path, report in zip(paths, reports, strict=True)
        for finding in report["findings"]
        for plan in finding["plans"]
    )


def check(suggestion: Suggestion) -> tuple[tuple[Operation, Problem], ...]:
    """Check each range of a plan by itself, and then all of them together."""
    source = suggestion.path.read_text(encoding="utf8")
    found: list[tuple[Operation, Problem]] = []
    operations = tuple(
        item for outer in suggestion.operations for item in outer.flatten()
    )

    for operation in operations:
        try:
            problems = _find_problems(source, suggestion.function, operation)
        except Unsupported as error:
            problems = (Problem(False, str(error)),)
        except (Refused, SyntaxError) as error:
            problems = (Problem(True, str(error)),)

        found.extend((operation, problem) for problem in problems)

    if found:
        return tuple(found)

    try:
        code = extract(source, suggestion.function, suggestion.operations)
        compile(code, "<plan>", "exec")
    except (Refused, SyntaxError) as error:
        return ((operations[0], Problem(True, f"The whole plan fails: {error}")),)

    return ()


def _parse_options() -> argparse.Namespace:
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("executable", help="The wanna-split program to ask.")
    parser.add_argument("folder", type=pathlib.Path, help="Look for *.py in here.")
    options = parser.parse_args()

    return options


def _ask_for_suggestions() -> tuple[tuple[pathlib.Path, ...], tuple[Suggestion, ...]]:
    """Read the command line and ask the program about every module."""
    options = _parse_options()
    paths = tuple(sorted(options.folder.rglob("*.py")))
    suggestions = suggest((find_program(options.executable),), paths)

    return paths, suggestions


def _report_problems(suggestions: tuple[Suggestion, ...]) -> collections.Counter[str]:
    """Check every suggestion, print each problem and count them by kind."""
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        results = tuple(pool.map(check, suggestions, chunksize=8))

    counts: collections.Counter[str] = collections.Counter()

    for suggestion, problems in zip(suggestions, results, strict=True):
        for operation, problem in problems:
            kind = "wrong" if problem.harmful else "untidy"
            counts[kind] += 1
            print(f"{kind.upper()} {suggestion.path}:{operation}")
            print(f"    {suggestion.function}: {problem.text}")

    return counts


def _main() -> None:
    """List every wrong suggestion and fail if there is one."""
    paths, suggestions = _ask_for_suggestions()

    counts = _report_problems(suggestions)

    total = sum(len(item.flatten()) for plan in suggestions for item in plan.operations)
    print(
        f"{len(paths)} files, {total} suggested ranges, "
        f"{counts['wrong']} wrong, {counts['untidy']} untidy"
    )

    raise SystemExit(bool(counts["wrong"]))


if __name__ == "__main__":
    _main()
