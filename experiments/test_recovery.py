"""Recreate each inlined caller and test the analyzer against its helper spans.

`cargo test` compares the suggestions for every case in `wanna-split/tests/recovery.rs`.
This file checks what those comparisons rest on. Each snapshot has to come from
its reference and has to behave the same.
"""

import json
import pathlib
import tempfile
import unittest

import check_recovery
import cli_report
from check_rez import check
from inline import CASES, ROOT, inline, recovery_cases
from structure import _compare


def _analyze(sources: tuple[str, ...]) -> tuple[list[cli_report.Finding], ...]:
    """Lint exactly the bytes produced by the inliner, with one start of Cargo."""
    with tempfile.TemporaryDirectory() as folder:
        paths = tuple(
            pathlib.Path(folder) / f"inlined_{index}.py"
            for index in range(len(sources))
        )

        for path, source in zip(paths, sources, strict=True):
            path.write_text(source, encoding="utf8")

        command = ("cargo", "run", "--quiet", "-p", "wanna-split", "--", "--json")
        report = cli_report.lint((*command, *paths))

    return tuple(file["findings"] for file in report)


class BoundaryTests(unittest.TestCase):
    """Compare exact outer ranges and flag extra suggestions as well as misses."""

    def test_inline_and_recover(self) -> None:
        """Regenerate the fixtures before asking the CLI to recover the boundaries."""
        references = tuple(
            (ROOT / case / "reference.py").read_text(encoding="utf8") for case in CASES
        )
        inlined = tuple(map(inline, references))
        reports = _analyze(tuple(source for source, _ in inlined))

        for case, (_, expected), findings in zip(CASES, inlined, reports, strict=True):
            with self.subTest(case=case):
                self.assertEqual(len(findings), 1)
                (plan,) = findings[0]["plans"]
                self.assertEqual(
                    [[op["start"], op["end"]] for op in plan], list(expected.values())
                )

    def test_snapshots(self) -> None:
        """Nobody can adjust a boundary by hand, in a new case or an old one."""
        for case in recovery_cases():
            with self.subTest(case=case):
                directory = ROOT / case
                source, expected = inline(
                    (directory / "reference.py").read_text(encoding="utf8")
                )
                self.assertEqual(
                    source, (directory / "source.py").read_text(encoding="utf8")
                )
                self.assertEqual(
                    expected, json.loads((directory / "expected.json").read_text())
                )

    def test_structure(self) -> None:
        """An exact copy matches, while full inlining loses the original groups."""
        for case in CASES:
            with self.subTest(case=case):
                reference = ROOT / case / "reference.py"
                self.assertTrue(_compare(reference, reference)["same_groups"])
                self.assertFalse(
                    _compare(reference, ROOT / case / "source.py")["same_groups"]
                )

    def test_behavior(self) -> None:
        """The expanded caller must preserve observable behavior."""
        for case in CASES:
            with self.subTest(case=case):
                check(case)

        for case in recovery_cases():
            if case not in CASES:
                with self.subTest(case=case):
                    check_recovery._check(case)

    def test_readable_caller(self) -> None:
        """The original entry points should not trigger another round of splitting."""
        callers = tuple(
            (ROOT / case / "reference.py")
            .read_text(encoding="utf8")
            .split("\n\n\ndef ", 1)[0]
            for case in CASES
        )

        for case, findings in zip(CASES, _analyze(callers), strict=True):
            with self.subTest(case=case):
                self.assertEqual(findings, [])


if __name__ == "__main__":
    unittest.main()
