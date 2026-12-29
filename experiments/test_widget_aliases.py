"""Compare the two recommended _canonicalize extractions with Clew's original."""

from __future__ import annotations

import functools
import hashlib
import json
import re
import unittest
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from types import CodeType, SimpleNamespace
from typing import TypedDict, Unpack, cast

_REVISIONS = Path(__file__).parent / "results" / "colin-kennedy" / "revisions.json"
_ELEMENT_SEPARATOR = "/"
_PREVIOUS = ("Previous", "qml:Previous", 0)


_VALID = (("a", "qml:One"), ("b", "foo.Two"))
_INVALID = (
    ("bad-key", "unreachable"),
    ("broken", "bad!"),
    ("plain", "short"),
    ("part", "qml:Three/part"),
)


class _Trial(TypedDict):
    baselineRequest: str
    guidance: str
    versions: dict[str, str]
    checks: int


@dataclass(frozen=True)
class Change:
    """One requested widget change."""
    widget: str
    next_to: str | None = None
    keep: int = 17


@dataclass(frozen=True)
class Case:
    """One input to replay."""
    name: str
    aliases: tuple[tuple[str, str], ...] = ()
    start: tuple[str, ...] = ()
    steps: tuple[tuple[Change, ...], ...] = ()


class Injected(RuntimeError):
    """Fail one external operation before applying its effects."""


class _Fields(TypedDict, total=False):
    widget: str
    next_to: str | None
    keep: int


class _Observed(TypedDict):
    result: object
    calls: tuple[tuple[object, ...], ...]
    layout: SimpleNamespace
    originals: tuple[object, ...]
    same_widgets: bool
    same_refs: bool
    same_start: bool
    same_steps: bool
    same_step: tuple[bool, ...]
    same_changes: tuple[bool, ...]
    same_change: tuple[bool, ...]


class WidgetAliasTests(unittest.TestCase):
    """Rewrites of the widget alias loader."""
    def test_reporting_precedes_deletion(self) -> None:
        """An invalid key is reported before it is deleted."""
        # Report the invalid key, parse "bad!", then fail in the second report.
        observed = _probe(_original_code(), _rejected_case(), fail_at=3)
        self.assertEqual(observed["result"], (Injected, (3,)))
        self.assertEqual(tuple(observed["layout"].widgets), ("broken", "plain", "part"))
        self.assertEqual(observed["layout"].refs, [_PREVIOUS])

    def test_failed_next_to_keeps_refs_and_only_completed_assignments(self) -> None:
        """A failed `next_to` keeps earlier assignments only."""
        # The last operation replaces the change. Its predecessor resolves next_to.
        failure = len(_probe(_original_code(), _steps_case())["calls"]) - 1
        observed = _probe(_original_code(), _steps_case(), failure)
        self.assertEqual(observed["calls"][-1][:2], ("resolve", "b"))
        self.assertEqual(observed["same_changes"], (False, True))
        self.assertEqual(observed["layout"].start, [("Start", 20)])
        self.assertEqual(
            observed["layout"].refs,
            [
                _PREVIOUS,
                ("Start", "foo.Start", 20),
                ("a", "qml:One", 30),
                ("b", "foo.Two", 31),
                ("a", "qml:One", 31),
                ("Last", "qml:Last", 40),
            ],
        )

    def _compare(self, programs: dict[str, CodeType]) -> int:
        checks = 0

        for case in _all_cases():
            normal = _probe(_original_code(), case)
            self.assertIsNone(normal["result"])

            for failure in range(len(normal["calls"]) + 1):
                expected = _probe(_original_code(), case, failure) if failure else normal

                if failure:
                    self.assertEqual(expected["result"], (Injected, (failure,)))
                    self.assertEqual(expected["calls"], normal["calls"][:failure])

                for label, program in programs.items():
                    with self.subTest(case=case.name, version=label, fail_at=failure):
                        self.assertEqual(_probe(program, case, failure), expected)

                checks += 1

        return checks

    def check_reviewed_pair(
        self, versions: dict[str, str], digests: tuple[str, str]
    ) -> int:
        """Supply reviewed SHA-256 pins in unaided, guided order. Count checks per edit."""
        programs = {
            label: _reviewed_program(versions[label], digest)
            for label, digest in zip(("unaided", "guided"), digests, strict=True)
        }

        return self._compare(programs)

    def test_recommended_boundaries(self) -> None:
        """The recommended boundaries keep the behavior."""
        self._compare({"extracted": _extracted()})

    def test_validation_and_resolution_rewrites(self) -> None:
        """Compare the new pair on ordinary layouts and at every callback failure."""
        pair = _trials()[0]
        self.assertTrue(pair["baselineRequest"].endswith(_reviewed_source()))
        self.assertIn("Lines 605-625: (layout)", pair["guidance"])
        checks = self.check_reviewed_pair(
            pair["versions"],
            (
                "9a2e90ec4da13fdd182c7c939e30a5fa554db3fe8cda8883a95990583eca790d",
                "64b8a7f94ab55abaacff387ffb0860f5475ec9fb666553320b7d91517a04587f",
            ),
        )
        self.assertEqual(checks, 79)
        self.assertEqual(pair["checks"], checks)


@functools.cache
def _reviewed_source() -> str:
    """The function that the trial asked to revise."""
    return _trials()[-1]["baselineRequest"].removeprefix(
        "revise this function for readability\n\n"
    )


@functools.cache
def _original_code() -> CodeType:
    """The compiled original function."""
    return _reviewed_program(
        _reviewed_source(), "36e20fed1193a1e9278ad2971e2ed2cac94ba805eb57e87d389168f919ba8af2"
    )


@functools.cache
def _rejected_case() -> Case:
    """An input that the original rejects."""
    return Case("deleted aliases", _INVALID, ("bad-key", "broken", "plain", "part"))


@functools.cache
def _steps_case() -> Case:
    """An input that records changes in order."""
    return Case(
        "ordered changes",
        _VALID,
        ("foo.Start",),
        ((Change("a"), Change("b", "a")), (Change("qml:Last", "b", keep=23),)),
    )


@functools.cache
def _all_cases() -> tuple[Case, ...]:
    """Every input to replay."""
    return (
        Case("empty"),
        Case("empty step", steps=((),)),
        Case("repeated aliases", _VALID, ("a", "a", "b", "foo.Other")),
        _rejected_case(),
        Case("mixed", _VALID + _INVALID, ("b", "bad!", "short"), ((Change("a", "part"),),)),
        Case("unicode", (("Δ9", "qml:One"), ("", "bad!")), ("Δ9",), ((Change("Δ9", ""),),)),
        Case("empty error message", (("x", "empty!"),), ("x",)),
        Case("direct", steps=((Change("qml:Two", "foo.Next"), Change("short", "bad!")),)),
        _steps_case(),
    )


def _reviewed_program(text: str, digest: str) -> CodeType:
    """Check the exact UTF-8 text before compiling any gallery example or edit."""
    if hashlib.sha256(text.encode()).hexdigest() != digest:
        raise ValueError("Review the _canonicalize example before executing it.")

    return compile(text, "loader.py", "exec")


def _trials() -> tuple[_Trial, ...]:
    """Read the archived pairs in display order."""
    return tuple(json.loads(_REVISIONS.read_bytes())["trials"]["8df51c"])




def _extracted() -> CodeType:
    """Move 586–601 and 605–625 verbatim apart from one level of indentation."""
    lines = _reviewed_source().splitlines()  # The prompt preserves the original line numbers.
    text = "\n".join(
        (
            *lines[:585],
            "        problem = _alias_problem(alias, written)",
            *lines[601:604],
            "    _resolve_widgets(layout)",
            "",
            "def _alias_problem(alias, written):",
            *(line.removeprefix("    ") for line in lines[585:601]),
            "    return problem",
            "",
            "def _resolve_widgets(layout):",
            *lines[604:625],
        )
    )

    return _reviewed_program(
        text, "5033dd296d61621f599ae1039b0112aea763a5191ea85886351bba8f50202a0a"
    )




def _probe(program: CodeType, case: Case, fail_at: int = 0) -> _Observed:
    """Retain the caller's original containers as well as the layout after the call."""
    widgets = {key: (text, line) for line, (key, text) in enumerate(case.aliases, 1)}
    refs = [_PREVIOUS]
    start = [(name, line) for line, name in enumerate(case.start, 20)]
    changes = tuple(
        [(change, line) for line, change in enumerate(group, 30 + 10 * i)]
        for i, group in enumerate(case.steps)
    )
    original_steps = tuple(SimpleNamespace(changes=group) for group in changes)
    steps = dict(enumerate(original_steps))
    layout = SimpleNamespace(widgets=widgets, refs=refs, start=start, steps=steps)
    calls: list[tuple[object, ...]] = []

    def record(*event: object) -> None:
        calls.append(event)

        if len(calls) == fail_at:
            raise Injected(fail_at)

    def error(path: Path, line: int, message: str) -> None:
        record("error", path, line, message, tuple(widgets))

    def parse_reference(text: str) -> SimpleNamespace:
        record("parse", text)

        if text in ("bad!", "empty!"):
            raise ValueError("invalid reference" if text == "bad!" else "")

        name, _, element = text.partition(_ELEMENT_SEPARATOR)

        return SimpleNamespace(
            source=name if ":" in name or "." in name else None,
            element=element or None,
            widget=re.split(r"[.:]", name)[-1],
        )

    def widget_id(
        text: str, aliases: dict[str, tuple[str, int]]
    ) -> tuple[str, object]:
        record("resolve", text, aliases is widgets, tuple(aliases.items()))

        if text in aliases:
            return text, aliases[text][0]

        try:
            ref = parse_reference(text)
        except ValueError:
            return text, None

        return ref.widget, ref.source

    def replace_change(change: Change, **fields: Unpack[_Fields]) -> Change:
        record("replace", change, fields)

        return replace(change, **fields)

    namespace = {
        "__builtins__": {"list": list, "str": str, "ValueError": ValueError},
        "re": re,
        "parse_reference": parse_reference,
        "_widget_id": widget_id,
        "replace": replace_change,
    }
    exec(program, namespace)  # noqa: S102

    try:
        canonicalize = cast(
            "Callable[[object, Path, SimpleNamespace], object]",
            namespace["_canonicalize"],
        )
        result = canonicalize(
            layout, Path("layout.yml"), SimpleNamespace(error=error)
        )
    except Injected as exc:
        result = type(exc), exc.args

    return {
        "result": result,
        "calls": tuple(calls),
        "layout": layout,
        "originals": (tuple(widgets.items()), refs, start, changes),
        "same_widgets": layout.widgets is widgets,
        "same_refs": layout.refs is refs,
        "same_start": layout.start is start,
        "same_steps": layout.steps is steps,
        "same_step": tuple(steps[i] is step for i, step in enumerate(original_steps)),
        "same_changes": tuple(steps[i].changes is old for i, old in enumerate(changes)),
        "same_change": tuple(
            change is original
            for i, group in enumerate(case.steps)
            for (change, _), original in zip(steps[i].changes, group, strict=True)
        ),
    }


if __name__ == "__main__":
    unittest.main()
