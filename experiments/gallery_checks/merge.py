"""Compare the reviewed merge edits at constructor and callback boundaries."""

import functools
from collections.abc import Callable, Sequence
from types import CodeType, SimpleNamespace
from typing import NamedTuple, cast

# test_rewrites reads these through whichever module a comparison names.
__all__ = ("all_cases", "observe")


class _Case(NamedTuple):
    """Supply the inputs for a fresh call to the original or a rewrite."""

    label: str
    format1: int
    format2: int
    empty: bool = False
    copy_on_store: bool = False




class _Observation(NamedTuple):
    """Save ordered calls and state even on a partial failure."""

    events: tuple[tuple[object, ...], ...]
    outcome: tuple[object, ...]
    published: tuple[tuple[str, object], ...]
    padded: tuple[object, ...]
    constructed: tuple[object, ...]


class _Injected(RuntimeError):
    pass


class _CopyingTable(SimpleNamespace):
    """A separate sensitivity check for replacing a local alias with a field read."""

    def __setattr__(self, name: str, value: object) -> None:
        if name == "PairValueRecord":
            value = list(cast("list[object]", value))

        super().__setattr__(name, value)


@functools.cache
def all_cases() -> tuple[_Case, ...]:
    """The inputs that both rewrites must handle alike."""
    return (
        _Case("both", 1, 2),
        _Case("first", 1, 0),
        _Case("second", 0, 2),
        _Case("neither", 0, 0),
        _Case("empty", 1, 2, empty=True),
    )


@functools.cache
def _copying_setter() -> _Case:
    """An input whose setter stores a copy."""
    return _Case("copying setter", 1, 2, copy_on_store=True)


def _freeze(value: object) -> object:
    if isinstance(value, SimpleNamespace):
        return tuple((key, _freeze(item)) for key, item in vars(value).items())

    if isinstance(value, (tuple, list)):
        return tuple(map(_freeze, value))

    return value


def observe(program: CodeType, case: _Case, fail_at: int = 0) -> _Observation:
    """Raise before event fail_at (one-based), or run through the final callback at zero."""
    events: list[tuple[object, ...]] = []
    constructed: list[SimpleNamespace] = []
    padded: list[list[object]] = []
    table = _CopyingTable if case.copy_on_store else SimpleNamespace
    output = table(_firstGlyph="Z", PairValueRecord=["old"], PairValueCount=1)
    # B falls back to an effective pair. A has no fallback. C belongs to both.
    rows = (
        ([], [])
        if case.empty
        else (
            [
                SimpleNamespace(SecondGlyph="A", Value1=0),
                SimpleNamespace(SecondGlyph="C"),
            ],
            [
                SimpleNamespace(SecondGlyph="B", Value2=8),
                SimpleNamespace(SecondGlyph="C", Value1=3, Value2=4),
            ],
        )
    )

    def event(*args: object) -> None:
        events.append(cast("tuple[object, ...]", _freeze(args)))

        if len(events) == fail_at:
            raise _Injected(f"{fail_at} {args[0]}")

    def align(
        font: object, names: Sequence[Sequence[str]], records: Sequence[Sequence[object]]
    ) -> tuple[list[str], list[list[object]]]:
        event("align", font, names, records)
        glyphs = sorted({glyph for row in names for glyph in row})

        for keys, row in zip(names, records, strict=True):
            pairs = dict(zip(keys, row, strict=True))
            padded.append([pairs.get(glyph) for glyph in glyphs])

        return glyphs, padded

    def pair() -> SimpleNamespace:
        event("pair", len(constructed))
        record = SimpleNamespace(serial=len(constructed))
        constructed.append(record)

        return record

    def value(fmt: object, src: object = "omitted") -> tuple[object, object]:
        event("value", fmt, src)

        return fmt, src

    def lookup(
        owner: object, subtable: str, first: str, second: str
    ) -> SimpleNamespace | None:
        event("lookup", owner is merger, subtable, first, second)

        if subtable == "left" and second == "B":
            return SimpleNamespace(Value1=7)

        return None

    def merge_lists(records: list[SimpleNamespace], aligned: object) -> None:
        event(
            "merge",
            records is output.PairValueRecord,
            aligned is padded,
            output,
            aligned,
        )

        if records:
            records[0].merged = True

    merger = SimpleNamespace(
        font="fixture",
        valueFormat1=case.format1,
        valueFormat2=case.format2,
        lookup_subtables=("left", "right"),
        mergeLists=merge_lists,
    )
    namespace = {
        "__builtins__": {"getattr": getattr, "enumerate": enumerate, "len": len},
        "ot": SimpleNamespace(PairValueRecord=pair),
        "otBase": SimpleNamespace(ValueRecord=value),
        "_merge_GlyphOrders": align,
        "_Lookup_PairPos_get_effective_value_pair": lookup,
    }
    exec(program, namespace)  # noqa: S102
    tables = [SimpleNamespace(PairValueRecord=row) for row in rows]

    try:
        merge = cast(
            "Callable[[object, object, object], object]", namespace["merge"]
        )
        result = merge(merger, output, tables)
    except _Injected as error:
        outcome: tuple[object, ...] = type(error).__name__, str(error)
    else:
        outcome = "return", _freeze(result)

    return _Observation(
        tuple(events),
        outcome,
        cast("tuple[tuple[str, object], ...]", _freeze(output)),
        cast("tuple[object, ...]", _freeze(padded)),
        cast("tuple[object, ...]", _freeze(constructed)),
    )
