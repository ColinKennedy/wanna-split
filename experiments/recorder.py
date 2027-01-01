"""Run one function in a world of fakes that writes down everything it does.

Every global, builtin, import and argument is a ``_Fake``. It accepts any
operation, adds a line to ``_World.events`` and answers with another fake. So
nothing here reads a file or opens a connection, and code from anywhere can
run. It still is no sandbox against code that sets out to escape.

A seed decides what a test says, how often a loop turns, which call fails and
when a stored function is called back. Two functions that do the same things in
the same order get the same answers, so their logs only differ once the
functions do.

The names ``instrument`` adds start with ``@``. Python code cannot spell them.
"""

import ast
import builtins
import collections.abc
import dis
import functools
import hashlib
import itertools
import random
import re
import sys
import types
import typing

from extract import CLEANERS, SELF_CLEANING
from routes import Place, Route, find_end, find_place

# A statement without a place of its own gets this from ``ast``.
_NOWHERE = (1, 0)
_MARK, _CATCH, _ERROR, _TEXT = "@mark", "@catch", "@error", "@text"
_CHECK, _DECIDE, _END, _NONE = "@check", "@decide", "@end", "@none"
_MOST_EVENTS = 1500
_MOST_STATEMENTS = 900
_MOST_ITEMS = 50
# Tests like to pass megabytes around. A longer text gets a fingerprint.
_LONGEST_TEXT = 5000
_DEEPEST = 4
# These finish with the functions they get before they return.
_IMMEDIATE = frozenset(("max", "min", "sort", "sorted"))
_HIDES_ERRORS = re.compile("suppress|raises", re.IGNORECASE)
# A class or function inside of another one prints its address and that name.
_ADDRESS = re.compile(r"[\w.]+(?=\.<locals>)| at 0x[0-9A-Fa-f]+")
# Each run takes one of each, so these lengths have no common factor.
_TRUTH_RATES = (0.5, 0.2, 0.8, 0.05, 0.95)
_FAILURE_RATES = (0.0, 0.0, 0.02, 0.1)
_NONE_RATES = (0.0, 0.1, 0.0)
# The same inside of a ``try``, because handlers would rarely run otherwise.
_RISKY_RATES = (0.0, 0.1, 0.02, 0.3, 0.05, 0.0, 0.2)
_ASSERTION_RATE = 0.97
_NO_ARGUMENT_RATE = 0.3
# How often ``fake is None`` holds.
_EMPTY_RATE = 0.25
# A run with a route takes these, so that little else stops it on the way.
_DIRECTED_RISK = 0.25
_OBEDIENCE_RATE = 0.9
_CALLBACK_RATE = 0.15
_HIDE_RATE = 0.5
_TURNS = (0, 1, 1, 2, 3)
_OPERATORS = (
    *("add", "sub", "mul", "matmul", "truediv", "floordiv", "mod", "divmod"),
    *("pow", "lshift", "rshift", "and", "xor", "or"),
)
_COMPARISONS = ("lt", "le", "gt", "ge", "eq", "ne")
_SIGNS = ("neg", "pos", "invert", "abs")


class _Stop(BaseException):
    """The run is long enough. No handler in the code under test gets this."""


class _Failure(Exception):
    """An error that a fake call raises, or one that the code makes itself."""

    def __init__(self, world: "_World", label: str) -> None:
        super().__init__(label)
        self._world = world

    def __getattr__(self, name: str) -> object:
        # Python looks for some special names on every error.
        if name.startswith("__"):
            raise AttributeError(name)

        return self._world.happen(f"get error {self}.{name}", name)


class _Never(Exception):
    """An ``except`` clause looks for this if it should miss an error."""


class Outcome(typing.NamedTuple):
    """Everything about one run that could differ between two functions."""

    events: tuple[str, ...]
    # How the function ended, and the globals that it has set.
    result: str
    # How many events came before each object cleaned up after itself.
    releases: tuple[tuple[str, int], ...]
    # The statements that started, and the ones from ``ends`` that finished.
    reached: frozenset[Place]
    # Whether the run was cut off, so that only its start means something.
    is_cut: bool


class _Builtins(dict[str, object]):
    """Send the body of a class to the globals, which it does not ask by itself."""

    def __init__(self, world: "_World") -> None:
        super().__init__(
            {"__build_class__": builtins.__build_class__, "__import__": world.load}
        )
        self._world = world

    def __missing__(self, name: str) -> object:
        return self._world[name]


class _World(dict[str, object]):
    """The globals of the code under test, and the log of what it did to them."""

    def __init__(self, seed: int, route: Route) -> None:
        """Choose how this run goes. Equal seeds and routes make equal choices."""
        super().__init__()
        self.events: list[str] = []
        self.releases: dict[str, int] = {}
        self.reached: set[Place] = set()
        self.is_cut = False
        self._random = random.Random(seed)
        self._truth_rate = _TRUTH_RATES[seed % len(_TRUTH_RATES)]
        self._failure_rate = _FAILURE_RATES[seed % len(_FAILURE_RATES)]
        self._none_rate = _NONE_RATES[seed % len(_NONE_RATES)]
        self._risky_rate = _RISKY_RATES[seed % len(_RISKY_RATES)]
        self._empty_rate = _EMPTY_RATE
        self._is_risky = False
        self._route = route
        self._visited: set[Place] = set()

        if route.is_directed:
            self._failure_rate = self._none_rate = self._empty_rate = 0.0
            self._risky_rate = _DIRECTED_RISK if route.needs_error else 0.0

        self._statements = 0
        self._callbacks: list[types.FunctionType] = []
        self._is_calling_back = False
        self._kept: list[object] = []
        self.update(
            {
                "__name__": "replayed",
                "__builtins__": _Builtins(self),
                _MARK: self._mark,
                _CATCH: self._catch,
                _CHECK: self._check,
                _DECIDE: self._decide,
                _END: self._end,
                _ERROR: self._make_error,
                _NONE: self._perhaps_none,
                _TEXT: self._wrap_text,
            }
        )
        self._own_names = frozenset(self)

    def __missing__(self, name: str) -> "_Fake":
        """Read a global that the code never set."""
        self._write(f"global {name}")

        return _Fake(self, name, name)

    def load(
        self,
        name: str,
        _globals: object = None,
        _locals: object = None,
        names: tuple[str, ...] | None = (),
        level: int = 0,
    ) -> "_Fake | None":
        """Import a fake module."""
        return self.happen(f"import {'.' * level}{name} {names or ''}", name)

    def _mark(self, line: int, column: int, is_risky: bool) -> None:
        self._statements += 1
        self._is_risky = is_risky
        self.reached.add((line, column))

        if self._statements > _MOST_STATEMENTS:
            self._cut()

    def _end(self, line: int, column: int) -> None:
        self.reached.add((line, column))

    def _cut(self) -> typing.Never:
        self.is_cut = True

        raise _Stop

    def _write(self, text: str) -> None:
        # A ``finally`` still runs after the cut, but its part of the log is lost.
        if self.is_cut or len(self.events) >= _MOST_EVENTS:
            self._cut()

        self.events.append(text)

    def _catch(self, kind: object = None) -> type[Exception]:
        """Decide whether an ``except`` clause fits the error."""
        return Exception if kind is None or self.choose(0.5) else _Never

    def _make_error(self, error: object, _cause: object = None) -> object:
        """Let the code raise a fake, which Python would refuse."""
        kind = error if type(error) is type else type(error)

        if issubclass(kind, BaseException):
            return error

        return _Failure(self, self.describe(error))

    def _check(self, value: object) -> bool:
        """Let most assertions pass, whatever they say. Otherwise tests end early."""
        self._write(f"assert {self.describe(value)}")

        return self.choose(_ASSERTION_RATE)

    def _decide(self, line: int, column: int, value: object) -> bool:
        """Answer a test, and follow the route on the first visit."""
        answer, place = bool(value), (line, column)
        is_new = place not in self._visited
        self._visited.add(place)

        if is_new and place in self._route.answers and self.choose(_OBEDIENCE_RATE):
            return self._route.answers[place]

        return answer

    def _perhaps_none(self, value: object) -> object:
        """Let ``value is None`` hold now and then, which no fake can do itself."""
        is_empty = type(value) is _Fake and self.choose(self._empty_rate)

        return None if is_empty else value

    def _wrap_text(self, text: str) -> "_Fake":
        """Let a method of a literal, such as ``", ".join``, accept fakes."""
        return _Fake(self, repr(text), "text")

    def choose(self, rate: float) -> bool:
        """Flip a coin that is the same for both functions."""
        return self._random.random() < rate

    def happen(
        self, text: str, name: str = "", *, can_be_none: bool = False
    ) -> "_Fake | None":
        """Log one operation, perhaps let it fail, and answer with a fake."""
        self._write(text)
        label = f"#{len(self.events)}"
        self._call_back()

        if self.choose(self._risky_rate if self._is_risky else self._failure_rate):
            raise _Failure(self, label)

        if name in SELF_CLEANING and can_be_none:
            return _SelfCleaning(self, label, name)

        if can_be_none and self.choose(self._none_rate):
            return None

        return _Fake(self, label, name)

    def _call_back(self) -> None:
        """Call a function that an earlier call was given and may have kept."""
        if self._is_calling_back or not self._callbacks:
            return

        if self.choose(_CALLBACK_RATE):
            self._is_calling_back = True

            try:
                self.call_function(self._random.choice(self._callbacks))
            finally:
                self._is_calling_back = False

    def _fill_parameters(self, function: types.FunctionType) -> object:
        code = function.__code__
        count = code.co_argcount - len(function.__defaults__ or ())
        arguments = [self.make(name) for name in code.co_varnames[:count]]
        first = code.co_argcount
        keywords = code.co_varnames[first : first + code.co_kwonlyargcount]

        return function(*arguments, **{name: self.make(name) for name in keywords})

    def call_function(self, function: types.FunctionType) -> None:
        """Call a function of the code under test with fake arguments."""
        result = self._fill_parameters(function)
        self._write(f"called back {self.describe(result)}")

    def make(self, label: str) -> "_Fake":
        """Make an argument."""
        return _Fake(self, label, label)

    def count_turns(self) -> int:
        """Decide how many items a fake has."""
        return self._random.choice(_TURNS)

    def receive(self, name: str, values: collections.abc.Iterable[object]) -> str:
        """Describe the arguments of a call, and keep what the call may keep."""
        texts = []

        for value in values:
            texts.append(self.describe(value))

            if type(value) is not types.FunctionType:
                # Somebody else may hold the object from here on.
                self._kept.append(value)
            elif name in _IMMEDIATE:
                self.call_function(value)
            else:
                self._callbacks.append(value)

        return ", ".join(texts)

    def describe(self, value: object, depth: int = 0) -> str:
        """Write a value down without an address. Something lazy runs first."""
        if isinstance(value, _Fake):
            return value._fake_label

        if depth > _DEEPEST:
            return "..."

        if isinstance(value, dict):
            pairs = (
                f"{self.describe(key, depth + 1)}: {self.describe(item, depth + 1)}"
                for key, item in itertools.islice(value.items(), _MOST_ITEMS)
            )

            return f"{{{', '.join(pairs)}}}"

        if isinstance(value, (set, frozenset)):
            # Two equal sets can keep their items in a different order.
            items = sorted(self.describe(item, depth + 1) for item in value)

            return f"{type(value).__name__}({', '.join(items[:_MOST_ITEMS])})"

        if isinstance(value, (list, tuple)):
            return f"{type(value).__name__}({self._describe_items(value, depth)})"

        if isinstance(value, types.GeneratorType):
            return f"generator({self._describe_items(value, depth)})"

        if isinstance(value, types.CoroutineType):
            return f"coroutine({self.describe(_drive(value), depth + 1)})"

        if isinstance(value, types.AsyncGeneratorType):
            return f"generator({self._describe_items(_pull(value), depth)})"

        if isinstance(value, slice):
            parts = (value.start, value.stop, value.step)

            return f"slice({self._describe_items(parts, depth)})"

        if isinstance(value, (str, bytes)):
            return _shorten(value)

        if value is None or isinstance(value, (bool, int, float, complex)):
            return repr(value)

        if isinstance(value, _World):
            return "globals"

        return f"{type(value).__name__} {getattr(value, '__name__', '')}".strip()

    def _describe_items(
        self, values: collections.abc.Iterable[object], depth: int
    ) -> str:
        items = itertools.islice(values, _MOST_ITEMS)

        return ", ".join(self.describe(item, depth + 1) for item in items)

    def release(self, label: str) -> None:
        """Note when an object cleans up, unless it has done so before."""
        self.releases.setdefault(label, len(self.events))

    def finish(self) -> tuple[str, tuple[tuple[str, int], ...]]:
        """Describe the globals that changed and every release before the end."""
        changed = {
            name: value for name, value in self.items() if name not in self._own_names
        }
        end = len(self.events)
        releases = tuple(
            sorted((label, at) for label, at in self.releases.items() if at < end)
        )

        return self.describe(
            {k: v for k, v in changed.items() if not isinstance(v, types.FunctionType)}
        ), releases


class _Operators:
    """Give a subclass every operator, since Python looks them up on the class."""

    __slots__ = ()

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()

        for word in (*_OPERATORS, *_COMPARISONS, *_SIGNS):
            setattr(cls, f"__{word}__", functools.partialmethod(cls._fake_log, word))

        for word in _OPERATORS:
            operate = functools.partialmethod(cls._fake_log, f"reversed {word}")
            setattr(cls, f"__r{word}__", operate)

    def _fake_log(self, verb: str, *values: object) -> object:
        raise NotImplementedError


class _Fake(_Operators):
    """Stand in for any object. Everything done to it goes into the log.

    That includes ``__class__``, which ``isinstance`` reads if the type does not
    match. So this module asks for ``type(value)``, or for ``_Fake`` first.
    """

    __slots__ = ("_fake_label", "_fake_name", "_fake_owner", "_fake_world")

    _fake_label: str
    _fake_name: str
    _fake_owner: "_Fake | None"
    _fake_world: _World

    def __init__(
        self, world: _World, label: str, name: str, owner: "_Fake | None" = None
    ) -> None:
        for key, value in (
            ("_fake_world", world),
            ("_fake_label", label),
            ("_fake_name", name),
            ("_fake_owner", owner),
        ):
            object.__setattr__(self, key, value)

    def _fake_log(self, verb: str, *values: object) -> "_Fake | None":
        world = self._fake_world
        texts = " ".join(map(world.describe, values))

        return world.happen(f"{verb} {self._fake_label} {texts}".rstrip())

    def __getattribute__(self, name: str) -> object:
        # Python never gets here for an operator. Only ``fake.__init__`` does.
        if name.startswith("_fake_") or name == "__mro_entries__":
            return object.__getattribute__(self, name)

        world = self._fake_world
        answer = typing.cast(
            "_Fake", world.happen(f"get {self._fake_label}.{name}", name)
        )

        if type(self) is _SelfCleaning and name in CLEANERS:
            # A bound method keeps its object alive.
            return _Fake(world, answer._fake_label, name, self)

        return answer

    def __setattr__(self, name: str, value: object) -> None:
        self._fake_world.receive("", (value,))
        self._fake_log(f"set .{name}", value)

    def __delattr__(self, name: str) -> None:
        self._fake_log(f"delete .{name}")

    def __call__(self, *values: object, **named: object) -> object:
        world, name = self._fake_world, self._fake_name

        if name == "keys" and not values and not named:
            # Python calls this for ``**fake`` and insists on text.
            self._fake_log("keys")

            return ("key_1", "key_2")[: world.count_turns()]

        texts = [world.receive(name, values)]
        texts.extend(f"{key}={world.receive(name, (named[key],))}" for key in named)

        if self._fake_owner is not None:
            world.release(self._fake_owner._fake_label)

        text = ", ".join(filter(None, texts))

        # A file with ``delete=False`` stays on disk.
        kind = "" if named.get("delete") is False else name

        return world.happen(f"call {self._fake_label}({text})", kind, can_be_none=True)

    def __getitem__(self, key: object) -> "_Fake | None":
        return self._fake_log("read item", key)

    def __setitem__(self, key: object, value: object) -> None:
        self._fake_world.receive("", (value,))
        self._fake_log("write item", key, value)

    def __delitem__(self, key: object) -> None:
        self._fake_log("delete item", key)

    def __contains__(self, item: object) -> bool:
        self._fake_log("contains", item)

        return self._fake_world.choose(0.5)

    def __iter__(self) -> collections.abc.Iterator["_Fake | None"]:
        count = _count_unpacked(sys._getframe(1))
        self._fake_log("iterate")

        return self._fake_items(count)

    def _fake_items(
        self, count: int | None
    ) -> collections.abc.Iterator["_Fake | None"]:
        turns = self._fake_world.count_turns() if count is None else count

        for _ in range(turns):
            yield self._fake_log("next")

    def __bool__(self) -> bool:
        world = self._fake_world
        self._fake_log("test")

        return world.choose(world._truth_rate)

    def __len__(self) -> int:
        self._fake_log("length")

        return self._fake_world.count_turns()

    def __index__(self) -> int:
        self._fake_log("number")

        return self._fake_world.count_turns()

    def __float__(self) -> float:
        return float(self.__index__())

    __int__ = __index__

    def __str__(self) -> str:
        self._fake_log("text")

        return f"<{self._fake_label}>"

    def __format__(self, specification: str) -> str:
        self._fake_log("format", specification)

        return f"<{self._fake_label}>"

    __repr__ = __str__

    def __hash__(self) -> int:
        # Python never randomizes the hash of a number, so sets keep an order.
        return int.from_bytes(self._fake_label.encode()) % (2**61 - 1)

    def __enter__(self) -> "_Fake | None":
        return self._fake_log("enter")

    def __exit__(
        self, kind: type[BaseException] | None, error: object, _trace: object
    ) -> bool:
        world = self._fake_world
        world.release(self._fake_label)

        if isinstance(error, _Stop):
            return False

        self._fake_log("exit", kind)

        return (
            kind is not None
            and bool(_HIDES_ERRORS.search(self._fake_name))
            and world.choose(_HIDE_RATE)
        )

    async def __aenter__(self) -> "_Fake | None":
        return self.__enter__()

    async def __aexit__(
        self, kind: type[BaseException] | None, error: object, trace: object
    ) -> bool:
        return self.__exit__(kind, error, trace)

    def __await__(self) -> collections.abc.Generator[None, None, "_Fake | None"]:
        yield from ()

        return self._fake_log("await")

    async def __aiter__(self) -> collections.abc.AsyncIterator["_Fake | None"]:
        self._fake_log("iterate")

        for item in self._fake_items(None):
            yield item

    def __mro_entries__(self, _bases: object) -> tuple[type, ...]:
        return ()


class _SelfCleaning(_Fake):
    """Note the moment when nobody holds this object any more."""

    __slots__ = ()

    def __del__(self) -> None:
        self._fake_world.release(self._fake_label)


class _Instrument(ast.NodeTransformer):
    """Count statements and let fakes go where Python insists on real objects."""

    def __init__(self, risky: frozenset[Place], ends: frozenset[Place]) -> None:
        self._risky = risky
        self._ends = ends

    def _mark(self, node: ast.stmt) -> collections.abc.Iterator[ast.stmt]:
        """Put a mark in front of a statement, unless ``extract`` has added it."""
        place = find_place(node)

        if place != _NOWHERE:
            values = (*place, place in self._risky)
            mark = ast.Expr(_call(_MARK, *map(ast.Constant, values)))

            yield ast.copy_location(mark, node)

        yield node

        if find_end(node) in self._ends:
            end = ast.Expr(_call(_END, *map(ast.Constant, find_end(node))))

            yield ast.copy_location(end, node)

    def generic_visit(self, node: ast.AST) -> ast.AST:
        """Mark each statement of every block."""
        super().generic_visit(node)

        for field, value in ast.iter_fields(node):
            if isinstance(value, list) and value and isinstance(value[0], ast.stmt):
                marked = itertools.chain.from_iterable(map(self._mark, value))
                setattr(node, field, list(marked))

        return node

    def _decide(self, node: ast.If | ast.While) -> ast.AST:
        place = map(ast.Constant, find_place(node))
        node.test = _call(_DECIDE, *place, node.test)

        return self.generic_visit(node)

    visit_If = visit_While = _decide

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> ast.AST:
        """Ask the world if the clause fits, and never catch ``_Stop``."""
        node.type = _call(_CATCH, *filter(None, (node.type,)))

        return self.generic_visit(node)

    def visit_Raise(self, node: ast.Raise) -> ast.AST:
        """Turn a fake into an error that Python can raise."""
        if node.exc is not None:
            node.exc = _call(_ERROR, *filter(None, (node.exc, node.cause)))
            node.cause = None

        return self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> ast.AST:
        """Evaluate the test, and then let the world decide."""
        node.test = _call(_CHECK, node.test)

        return self.generic_visit(node)

    def visit_Attribute(self, node: ast.Attribute) -> ast.AST:
        """Wrap a literal text whose method is about to be called."""
        node.value = _wrap_text(node.value)

        return self.generic_visit(node)

    def visit_BinOp(self, node: ast.BinOp) -> ast.AST:
        """Wrap the template in ``"%s" % value``."""
        if isinstance(node.op, ast.Mod):
            node.left = _wrap_text(node.left)

        return self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> ast.AST:
        """Help with ``value in "abc"`` and ``value is None``."""
        last = node.comparators[-1]

        if isinstance(last, ast.Constant) and last.value is None:
            node.left = _call(_NONE, node.left)

        node.comparators = [
            _wrap_text(item) if isinstance(operator, (ast.In, ast.NotIn)) else item
            for operator, item in zip(node.ops, node.comparators, strict=True)
        ]

        return self.generic_visit(node)


def _shorten(text: str | bytes) -> str:
    """Write a text down without addresses, or only its fingerprint."""
    if len(text) <= _LONGEST_TEXT:
        return _ADDRESS.sub("", repr(text))

    raw = text.encode("utf8", "replace") if isinstance(text, str) else text

    return f"{type(text).__name__} {len(text)} {hashlib.sha256(raw).hexdigest()}"


def _count_unpacked(frame: types.FrameType) -> int | None:
    """Look up how many names ``a, b = fake`` needs. Other loops do not say."""
    operation, argument = frame.f_code.co_code[frame.f_lasti :][:2]
    name = dis.opname[operation]

    if name == "UNPACK_SEQUENCE":
        return argument

    return argument + 1 if name == "UNPACK_EX" else None


def _drive(coroutine: types.CoroutineType[object, object, object]) -> object:
    """Run a coroutine to its end. Fakes never make it wait."""
    try:
        coroutine.send(None)
    except StopIteration as stop:
        return stop.value

    coroutine.close()

    return None


def _pull(
    generator: types.AsyncGeneratorType[object, object],
) -> collections.abc.Iterator[object]:
    """Read an asynchronous generator like an ordinary one."""
    while True:
        try:
            generator.__anext__().send(None)
        except StopIteration as stop:
            yield stop.value
        except StopAsyncIteration:
            return


def _call(name: str, *arguments: ast.expr) -> ast.Call:
    return ast.Call(ast.Name(name, ast.Load()), list(arguments), [])


def _wrap_text(node: ast.expr) -> ast.expr:
    is_text = isinstance(node, ast.JoinedStr) or (
        isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes))
    )

    return _call(_TEXT, node) if is_text else node


def instrument(
    functions: collections.abc.Iterable[ast.stmt],
    risky: frozenset[Place],
    ends: frozenset[Place] = frozenset(),
) -> types.CodeType:
    """Compile functions, which this changes, for ``observe``.

    ``risky`` comes from ``routes.find_risky`` for the original function. A
    statement has to keep its risk when it moves, or the runs would not be alike.
    ``Outcome.reached`` tells which of ``ends`` a run got past.
    """
    module = ast.Module(list(functions), [])
    _Instrument(risky, ends).visit(module)

    return compile(
        ast.fix_missing_locations(module),
        "<replay>",
        "exec",
        dont_inherit=True,
        optimize=0,
    )


def _fill_named(world: _World, function: types.FunctionType) -> dict[str, object]:
    """Make a fake for every parameter, or sometimes ``None`` for an optional one."""
    code = function.__code__
    count = code.co_argcount
    optional = {
        *code.co_varnames[count - len(function.__defaults__ or ()) : count],
        *(function.__kwdefaults__ or ()),
    }

    return {
        name: None
        if name in optional and world.choose(_NO_ARGUMENT_RATE)
        else world.make(name)
        for name in code.co_varnames[: count + code.co_kwonlyargcount]
    }


def _make_arguments(
    world: _World, function: types.FunctionType
) -> tuple[list[object], dict[str, object]]:
    """Make everything that the function takes, by position and by name."""
    code = function.__code__
    keywords = _fill_named(world, function)
    arguments = [keywords.pop(name) for name in code.co_varnames[: code.co_argcount]]

    if code.co_flags & 0x04:
        arguments += (world.make("extra_1"), world.make("extra_2"))

    if code.co_flags & 0x08:
        keywords["extra"] = world.make("extra")

    return arguments, keywords


def observe(code: types.CodeType, name: str, seed: int, route: Route) -> Outcome:
    """Run the function ``name`` of some instrumented code once."""
    world = _World(seed, route)

    try:
        exec(code, world)  # noqa: S102 - the world has no real names
        # A recursive call is like any other call and gets a fake.
        function = typing.cast("types.FunctionType", world.pop(name))
        arguments, keywords = _make_arguments(world, function)
        result = f"returned {world.describe(function(*arguments, **keywords))}"
    except _Stop:
        result = "cut"
    except Exception as error:  # noqa: BLE001 - both functions have to fail alike
        text = str(error) if isinstance(error, _Failure) else ""
        result = f"raised {type(error).__name__} {text}"

    try:
        changed, releases = world.finish()
    except (Exception, _Stop):  # noqa: BLE001 - a lazy global may fail as well
        changed, releases = "unknown", ()

    return Outcome(
        tuple(world.events),
        f"{result} {changed}",
        releases,
        frozenset(world.reached),
        world.is_cut,
    )
