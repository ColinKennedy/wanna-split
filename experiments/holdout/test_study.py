"""Offline regression tests for the fresh-function comparison."""

import json
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

from ..results.holdout_view import _build
from . import study
from .rez import checks as rez


class SampleTests(unittest.TestCase):
    """Verify the archived comparison without running any model responses."""

    def test_each_original_has_one_outcome(self) -> None:
        """Cover abstentions and failed rewrites as well as the passing pairs."""
        directory = Path(__file__).resolve().parents[1] / "results"
        data = json.loads((directory / "holdout.json").read_bytes())
        cases = study.sample()
        self.assertEqual(len({case.name() for case in cases}), 40)

        for case, row in zip(cases, data["cases"], strict=True):
            with self.subTest(case=case.name()):
                self.assertEqual(row["slug"], case.name())
                self.assertEqual(row["function"], case.function)
                self.assertEqual(row["origin"], case.origin)
                source = (case.directory() / "source.py").read_text(encoding="utf8")
                self.assertEqual(source, row["source"].replace("\r\n", "\n"))

                if row["status"] != "scored":
                    self.assertNotIn("votes", row)
                    self.assertNotIn("outcome", row)

                    continue

                self.assertGreater(row["checks"], 0)
                self.assertTrue(row["guidance"].startswith("RTB:"))
                self.assertEqual(
                    {v["guided_first"] for v in row["votes"]}, {True, False}
                )

        outcomes = Counter(row.get("outcome", row["status"]) for row in data["cases"])
        self.assertEqual(
            outcomes,
            {"guided": 6, "unaided": 3, "tie": 1, "abstained": 29, "failed": 1},
        )
        # The viewer also verifies all three verdicts against the two raw votes.
        self.assertEqual(
            _build(data).replace("\r\n", "\n"),
            (directory / "holdout.html").read_text(encoding="utf8"),
        )

    def test_rez_checks_detect_changed_results_and_effects(self) -> None:
        """Use one independent fault per original, including the invalid edit pair."""
        for slug, before, after in (
            ("move-options", "arguments.partial_matches,", "False,"),
            ("replacement-span", "return [-1, -1]", "return (-1, -1)"),
            ("expand-paths", 'endswith(".py")', 'endswith(".PY")'),
            ("has-documentation", "if remote_file:", "if not remote_file:"),
            ("nearest-node", "index + 1", "index + 2"),
            ("path-parts", "parts.reverse()", "pass"),
            ("repository-guess", "folders + files", "files"),
        ):
            with self.subTest(slug=slug):
                source = (Path(__file__).parent / "rez" / slug / "source.py").read_text(
                    encoding="utf8"
                )
                self.assertGreaterEqual(rez._check(slug, source), 6)

                with self.assertRaises(AssertionError):
                    rez._check(slug, source.replace(before, after))


class ReviewTests(unittest.TestCase):
    """Keep the behavior check between generation and judging."""

    def test_invalid_or_modified_code_cannot_be_graded(self) -> None:
        """Reject a missing definition and changes to a module after its check."""
        case = next(case for case in study.sample() if case.slug == "replacement-span")
        original = (case.directory() / "source.py").read_bytes()

        with tempfile.TemporaryDirectory() as temporary:
            trial = Path(temporary)
            (trial / "source.py").write_bytes(original)
            (trial / "review").mkdir()
            first = trial / "review" / "1-1.py"
            second = trial / "review" / "1-2.py"
            first.write_bytes(original)
            second.write_text("    return []", encoding="utf8")
            study._check_reviewed(case, trial)

            with patch.object(subprocess, "run") as request:
                self.assertFalse(study._judge(trial))
                request.assert_not_called()

            second.write_bytes(original)
            study._check_reviewed(case, trial)
            self.assertTrue(study.passed(trial))
            first.write_bytes(original + b"\n# changed")

            with self.assertRaisesRegex(ValueError, "changed after review"):
                study.passed(trial)

    def test_callable_interface(self) -> None:
        """Names, calling convention and typed defaults must survive a rewrite."""
        expected = study._signature("def f(name, *, enabled=True): pass", "f")

        for parameters in (
            "item, *, enabled=True",
            "name, enabled=True",
            "name, *, enabled=1",
        ):
            self.assertNotEqual(
                study._signature(f"def f({parameters}): pass", "f"), expected
            )

        for source in ("import os\ndef f(): pass", "def g(): pass"):
            with self.assertRaises(ValueError):
                study._signature(source, "f")


if __name__ == "__main__":
    unittest.main()
