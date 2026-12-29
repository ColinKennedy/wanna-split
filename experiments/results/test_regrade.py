"""Check the regrade audit with synthetic records and no model calls."""

import json
import tempfile
import unittest
from pathlib import Path

import regrade
from export import OUTPUT
from regrade import _JUDGE, find_consensus, read_exact_text, read_votes


class RegradeTests(unittest.TestCase):
    """Recreate both orders for one pair without needing the private run files."""

    def _write_judgments(self, rubric: str) -> None:
        """Save one judgment for each presentation order."""
        for index, (a, b, letter) in enumerate(
            (("baseline", "guided", "B"), ("guided", "baseline", "A"))
        ):
            verdict = {
                "caller": letter,
                "implementation": "tie",
                "winner": letter,
                "caller_reason": "clear",
                "implementation_reason": "equal",
                "reason": "clear",
                "risk": "none",
            }
            record = {
                "prompt": f"{rubric}\nOriginal\ninput\nA\n{a}\nB\n{b}",
                "guided_first": bool(index),
                "condition": "Review",
                "response": {"result": json.dumps(verdict), "modelUsage": {_JUDGE: {}}},
            }
            (self.folder / f"1-2-{index}.json").write_bytes(json.dumps(record).encode())

    def setUp(self) -> None:
        """Record opposite presentation orders with the same overall preference."""
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        run = Path(directory.name)
        self.folder = run / "judgments-v2"
        self.folder.mkdir()
        rubric = read_exact_text(OUTPUT.parent / "judge-v2.md")
        (self.folder / "rubric.md").write_bytes(rubric.encode())
        (run / "source.py").write_bytes(b"input")
        (run / "review").mkdir()
        (run / "review" / "1-1.py").write_bytes(b"baseline")
        (run / "review" / "1-2.py").write_bytes(b"guided")
        self.row: regrade.Row = {
            "id": "1-2",
            "baseline": "1-1",
            "condition": "Review",
            "votes": ["guided", "guided"],
            "outcome": "guided",
        }

        self._write_judgments(rubric)

    def test_decode(self) -> None:
        """The candidate letters change places but the guided candidate wins both."""
        first, second = read_votes(self.folder, self.row, True)
        self.assertTrue(first["guided_first"])
        self.assertFalse(second["guided_first"])
        self.assertEqual(first["caller"], second["caller"])
        self.assertEqual(first["implementation"], "tie")
        self.assertEqual(find_consensus("tie", "guided"), "disagreement")

    def test_detect_bad_records(self) -> None:
        """Reject mismatched order, prompt, model or incomplete explanation."""
        path = self.folder / "1-2-0.json"
        original = json.loads(read_exact_text(path))
        response = original["response"]
        partial = json.loads(response["result"]) | {"caller_reason": ""}
        missing = json.loads(response["result"])
        del missing["winner"]

        for change in (
            {"guided_first": True},
            {"prompt": original["prompt"] + "hint"},
            {"response": response | {"modelUsage": {"different": {}}}},
            {"response": response | {"result": json.dumps(partial)}},
            {"response": response | {"result": json.dumps(missing)}},
        ):
            with self.subTest(change=tuple(change)), self.assertRaises(ValueError):
                path.write_bytes(json.dumps(original | change).encode())
                read_votes(self.folder, self.row, True)

    def test_repeated_order(self) -> None:
        """A valid prompt repeated twice cannot establish order agreement."""
        (self.folder / "1-2-0.json").write_bytes(
            (self.folder / "1-2-1.json").read_bytes()
        )

        with self.assertRaisesRegex(ValueError, "Invalid orders"):
            read_votes(self.folder, self.row, True)


if __name__ == "__main__":
    unittest.main()
