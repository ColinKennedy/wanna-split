"""Run a case's original and inlined code side by side, with fake dependencies.

Each case that came with a ``behavior.py`` describes its own scenarios.

``SCENARIOS``
    A tuple with one value per run. The value can be anything.
``prepare(events, scenario)``
    Returns the positional arguments for the entry point and a mapping of the
    globals it reads. Hang fakes on ``events``, a fresh ``Mock``, so that each
    external call is compared in order. For a method, put the attributes of
    ``self`` in a mapping under the key ``"self"``.

Between them the scenarios have to run every statement of the inlined source.
Some real code has a line that nothing can reach. List the text of such a line
in an optional tuple, ``UNREACHABLE``, and say why in a comment.
"""

import ast
import collections.abc
import pathlib
import re
import runpy
import sys
import types
import typing
from unittest import mock

import inline

if typing.TYPE_CHECKING:
    from _typeshed import TraceFunction

_IDENTITY = re.compile(r" id='\d+'| at 0x[0-9A-Fa-f]+")
_NO_LINES: frozenset[int] = frozenset()


class _Observation(typing.NamedTuple):
    """Everything about one run that a caller could notice."""

    outcome: str
    arguments: str
    events: str


class _Function(typing.Protocol):
    def __call__(self, *args: object) -> object: ...


class _Prepare(typing.Protocol):
    def __call__(
        self, events: mock.Mock, scenario: object
    ) -> tuple[tuple[object, ...], dict[str, object]]: ...


def _show(value: object) -> str:
    """Leave out the memory addresses, which differ between two equal runs."""
    return _IDENTITY.sub("", repr(value))


def _load(
    path: pathlib.Path, environment: collections.abc.Mapping[str, object]
) -> "_Function":
    """Find the entry point, bound to an instance or a class if it needs one."""
    names = runpy.run_path(str(path), init_globals=dict(environment))
    first = next(
        node
        for node in ast.parse(path.read_text(encoding="utf8")).body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef))
    )

    if isinstance(first, ast.FunctionDef):
        return typing.cast("_Function", names[first.name])

    owner = typing.cast("type", names[first.name])
    new = typing.cast("collections.abc.Callable[[type], object]", owner.__new__)
    instance = new(owner)
    state = typing.cast("dict[str, object]", environment.get("self", {}))

    for key, value in state.items():
        setattr(instance, key, value)

    method = next(node for node in first.body if isinstance(node, ast.FunctionDef))

    return typing.cast("_Function", getattr(instance, method.name))


def observe(
    path: pathlib.Path,
    prepare: "_Prepare",
    scenario: object,
) -> tuple[_Observation, frozenset[int]]:
    """Run one scenario and collect the lines of ``path`` that it reached."""
    events = mock.Mock()
    arguments, environment = prepare(events, scenario)
    function = _load(path, environment)
    lines: set[int] = set()

    def trace(
        frame: types.FrameType, event: str, _: object
    ) -> "TraceFunction | None":
        own = frame.f_code.co_filename == str(path)

        if own and event == "line":
            lines.add(frame.f_lineno)

        return trace if own else None

    previous = sys.gettrace()
    sys.settrace(trace)

    try:
        result = function(*arguments)
    except (Exception, SystemExit) as error:  # noqa: BLE001 - failures have to match too
        result = type(error), error.args
    finally:
        sys.settrace(previous)

    observation = _Observation(
        _show(result), _show(arguments), _show(events.mock_calls)
    )

    return observation, frozenset(lines)


def _is_silent(node: ast.stmt) -> bool:
    """Find statements that Python may never report, even when it passes them."""
    is_docstring = isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)

    return is_docstring or isinstance(
        node, (ast.Continue, ast.Pass, ast.Break, ast.Try, ast.Nonlocal, ast.Global)
    )


def _statement_lines(path: pathlib.Path) -> frozenset[int]:
    """List the lines that the scenarios have to reach between them."""
    function = next(
        node
        for node in ast.walk(ast.parse(path.read_text(encoding="utf8")))
        if isinstance(node, ast.FunctionDef)
    )

    return frozenset(
        node.lineno
        for node in ast.walk(function)
        if isinstance(node, ast.stmt) and node is not function and not _is_silent(node)
    )


def _replay(
    behavior: dict[str, object], case: str, directory: pathlib.Path
) -> "tuple[frozenset[int], set[_Observation]]":
    """Require the source to behave like the reference in every scenario."""
    reached = _NO_LINES
    outcomes = set()

    prepare = typing.cast("_Prepare", behavior["prepare"])

    for scenario in typing.cast("tuple[object, ...]", behavior["SCENARIOS"]):
        expected, _ = observe(directory / "reference.py", prepare, scenario)
        actual, lines = observe(directory / "source.py", prepare, scenario)

        if actual != expected:
            raise AssertionError(
                f"{case} {scenario!r}\nexpected {expected}\nactual   {actual}"
            )

        if "NameError" in expected.outcome or "UnboundLocalError" in expected.outcome:
            raise AssertionError(
                f"{case} {scenario!r} lacks a fake: {expected.outcome}"
            )

        reached |= lines
        outcomes.add(expected)

    return reached, outcomes


def _run_scenarios(
    behavior: dict[str, object], case: str, directory: pathlib.Path
) -> "tuple[frozenset[int], set[_Observation]]":
    """Compare each scenario and collect the outcomes and the lines never reached."""
    reached, outcomes = _replay(behavior, case, directory)

    missed = _statement_lines(directory / "source.py") - reached

    return missed, outcomes


def _check(case: str) -> None:
    """Compare every scenario of a case and require them to run all of its code."""
    directory = inline.ROOT / case
    behavior = runpy.run_path(str(directory / "behavior.py"))
    missed, outcomes = _run_scenarios(behavior, case, directory)
    code = (directory / "source.py").read_text(encoding="utf8").splitlines()
    texts = sorted(code[line - 1].strip() for line in missed)

    if texts != sorted(behavior.get("UNREACHABLE", ())):
        raise AssertionError(f"{case} never runs lines {sorted(missed)}: {texts}")

    if len(outcomes) < 2:
        raise AssertionError(f"{case} has scenarios that all do the same thing")


if __name__ == "__main__":
    for name in sys.argv[1:]:
        print(name, inline.write(name))
        _check(name)
