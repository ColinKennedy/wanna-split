"""Compare VersionCommand.handle traces on the inspected source and four edits."""

import functools
from collections.abc import Callable
from dataclasses import dataclass
from itertools import product
from types import CodeType, MappingProxyType, SimpleNamespace
from typing import Protocol, cast

# test_rewrites reads these through whichever module a comparison names.
__all__ = ("all_cases", "observe")

_BUILTINS = MappingProxyType(
    {
        "__build_class__": __build_class__,
        "int": int,
        "str": str,
        "dict": dict,
        "staticmethod": staticmethod,
    }
)


_FLAGS = (False, True)
_LAYOUTS = (
    "both",
    "project-only",
    "poetry-only",
    "neither",
    "no-project",
    "no-tool",
    "no-poetry",
    "empty",
    "shared",
)


@dataclass(frozen=True)
class _Case:
    """Select command flags, document layout and optional observable fields."""

    request: str | None
    short: bool
    dry_run: bool = False
    next_phase: bool = False
    layout: str = "both"
    trace_text: bool = False
    trace_package: bool = False




@dataclass(frozen=True)
class _Observation:
    """Save ordered calls and state even on a partial failure."""

    outcome: tuple[object, ...]
    events: tuple[tuple[object, ...], ...]
    messages: tuple[str, ...]
    document: tuple[object, ...]
    writes: tuple[tuple[object, ...], ...]


class _Injected(Exception):
    """Fail just before the selected callback takes effect."""


class _Record(Protocol):
    def __call__(self, *event: object) -> None: ...


class _Command(Protocol):
    argument: Callable[[str], object]
    option: Callable[[str], object]
    increment_version: Callable[[str, str, bool], object]
    line: Callable[[str], None]
    poetry: SimpleNamespace

    def handle(self) -> object: ...


class _MakeTable(Protocol):
    def __call__(self, label: str, **fields: object) -> dict[str, object]: ...


@functools.cache
def all_cases() -> tuple[_Case, ...]:
    """Every request, with and without the short form."""
    return (
        *(_Case(request, short) for request, short in product((None, ""), _FLAGS)),
        *(_Case("minor", short, True, phase) for short, phase in product(_FLAGS, repeat=2)),
        *(
            _Case("patch", short, False, phase, layout)
            for short, phase, layout in product(_FLAGS, _FLAGS, _LAYOUTS)
        ),
    )


def _snapshot(table: dict[str, object]) -> tuple[object, ...]:
    """Keep table identities and field values at this point in the trace."""
    fields = tuple(
        (key, _snapshot(value) if isinstance(value, dict) else value)
        for key, value in table.items()
    )

    return getattr(table, "label", "copy"), fields


def _build_tables(
    table: "_MakeTable", layout: str
) -> tuple[dict[str, object], dict[str, object]]:
    """Fill the tables and drop the version fields."""
    project = table("project", name="demo", version="1.2.3")
    poetry = (
        project
        if layout == "shared"
        else table("poetry", version="", description="keep")
    )
    tool = table("tool", poetry=poetry)
    root = table("root", project=project, tool=tool, untouched=True)

    if layout in ("poetry-only", "neither"):
        del project["version"]

    if layout in ("project-only", "neither"):
        del poetry["version"]

    return root, tool


def _build_document(table: "_MakeTable", layout: str) -> dict[str, object]:
    """Fill the tables and drop the parts that the layout leaves out."""
    root, tool = _build_tables(table, layout)

    if layout == "no-project":
        del root["project"]

    if layout == "no-tool":
        del root["tool"]

    if layout == "no-poetry":
        del tool["poetry"]

    return root


def _document(layout: str, record: "_Record") -> dict[str, object]:
    """Make fresh metadata with optional fields and a shared-table case."""

    class Table(dict[str, object]):
        def __init__(self, label: str, **fields: object) -> None:
            super().__init__(fields)
            self.label = label

        def get(self, key: str, default: object = None) -> object:
            record("get", self.label, key)

            return super().get(key, default)

        def __contains__(self, key: object) -> bool:
            record("contains", self.label, key)

            return super().__contains__(key)

        def __setitem__(self, key: str, value: object) -> None:
            record("set", self.label, key, value)
            super().__setitem__(key, value)

    if layout == "empty":
        return Table("root")

    root = _build_document(Table, layout)

    return root


def observe(program: CodeType, case: _Case, fail_at: int = 0) -> _Observation:
    """Run one verified command with fresh inputs, retaining partial state on failure."""
    events: list[tuple[object, ...]] = []
    messages: list[str] = []
    writes: list[tuple[object, ...]] = []

    def record(*event: object) -> None:
        events.append(event)

        if len(events) == fail_at:
            raise _Injected(event[0])

    document = _document(case.layout, record)
    options = {
        "short": case.short,
        "dry-run": case.dry_run,
        "next-phase": case.next_phase,
    }

    def write(content: dict[str, object]) -> None:
        state = _snapshot(content)
        record("write", content is document, state)
        writes.append(state)

    def respond(result: object, *event: object) -> object:
        record(*event)

        return result

    def line(message: str) -> None:
        record("line", message)
        messages.append(message)

    class Version:
        def __init__(self, text: str) -> None:
            self.value = text

            if not case.trace_text:
                self.text = text

        def __getattr__(self, name: str) -> object:
            if name == "text":
                return respond(self.value, "version.text")

            raise AttributeError(name)

        def to_string(self) -> object:
            return respond(self.value, "version.to_string")

        def __str__(self) -> str:
            return cast("str", respond(self.value, "version.__str__"))

    def increment(current: str, requested: str, phase: bool) -> Version:
        record("increment", current, requested, phase)

        return Version("1.2.4rc1" if phase else "1.2.4")

    package = SimpleNamespace(pretty_name="demo", pretty_version="1.2.3")

    class Poetry(SimpleNamespace):
        def __getattr__(self, name: str) -> object:
            if name == "package":
                return respond(package, "poetry.package")

            raise AttributeError(name)

    namespace = {"__builtins__": _BUILTINS, "__name__": "reviewed"}
    exec(program, namespace)  # noqa: S102
    command = cast(Callable[[], _Command], namespace["VersionCommand"])()
    command.argument = lambda key: respond(case.request, "argument", key)
    command.option = lambda key: respond(options[key], "option", key)
    command.increment_version = increment
    command.line = line
    command.poetry = Poetry(
        file=SimpleNamespace(read=lambda: respond(document, "read"), write=write)
    )

    if not case.trace_package:
        command.poetry.package = package

    try:
        result = command.handle()
        outcome: tuple[object, ...] = ("return", type(result).__name__, result)
    except _Injected as error:
        outcome = ("raise", type(error).__name__, str(error))

    return _Observation(
        outcome, tuple(events), tuple(messages), _snapshot(document), tuple(writes)
    )
