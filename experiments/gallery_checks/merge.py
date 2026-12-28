"""Compare the reviewed merge edits at constructor and callback boundaries."""

from types import CodeType, SimpleNamespace
from typing import NamedTuple


class Case(NamedTuple):
    """Supply the inputs for a fresh call to the original or a rewrite."""

    label: str
    format1: int
    format2: int
    empty: bool = False
    copy_on_store: bool = False


CASES = (
    Case("both", 1, 2),
    Case("first", 1, 0),
    Case("second", 0, 2),
    Case("neither", 0, 0),
    Case("empty", 1, 2, empty=True),
)
COPYING_SETTER = Case("copying setter", 1, 2, copy_on_store=True)


class Observation(NamedTuple):
    """Save ordered calls and state even on a partial failure."""

    events: tuple
    outcome: tuple
    published: tuple
    padded: tuple
    constructed: tuple


class _Injected(RuntimeError):
    pass


def _freeze(value):
    if isinstance(value, SimpleNamespace):
        return tuple((key, _freeze(item)) for key, item in vars(value).items())
    if isinstance(value, (tuple, list)):
        return tuple(map(_freeze, value))
    return value


class _CopyingTable(SimpleNamespace):
    """A separate sensitivity check for replacing a local alias with a field read."""

    def __setattr__(self, name, value):
        super().__setattr__(name, value.copy() if name == "PairValueRecord" else value)


def observe(program: CodeType, case: Case, fail_at: int = 0) -> Observation:
    """Raise before event fail_at (one-based), or run through the final callback at zero."""
    events = []
    constructed = []
    padded = []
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

    def event(*args):
        events.append(_freeze(args))
        if len(events) == fail_at:
            raise _Injected(f"{fail_at} {args[0]}")

    def align(font, names, records):
        event("align", font, names, records)
        glyphs = sorted({glyph for row in names for glyph in row})
        for keys, row in zip(names, records, strict=True):
            pairs = dict(zip(keys, row, strict=True))
            padded.append([pairs.get(glyph) for glyph in glyphs])
        return glyphs, padded

    def pair():
        event("pair", len(constructed))
        record = SimpleNamespace(serial=len(constructed))
        constructed.append(record)
        return record

    def value(fmt, src="omitted"):
        event("value", fmt, src)
        return fmt, src

    def lookup(owner, subtable, first, second):
        event("lookup", owner is merger, subtable, first, second)
        if subtable == "left" and second == "B":
            return SimpleNamespace(Value1=7)
        return None

    def merge_lists(records, aligned):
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
        result = namespace["merge"](merger, output, tables)
    except _Injected as error:
        outcome = type(error).__name__, str(error)
    else:
        outcome = "return", _freeze(result)
    return Observation(
        tuple(events), outcome, _freeze(output), _freeze(padded), _freeze(constructed)
    )
