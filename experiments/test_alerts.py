"""Verify alert behavior checks against the original and deliberate faults."""

import itertools
import pathlib
import runpy
import unittest
from typing import cast

import check

_SOURCE = pathlib.Path(__file__).parent / "cases" / "alerts" / "source.py"
_SEND_ALERTS = runpy.run_path(str(_SOURCE))["send_alerts"]
_CALLS = (
    ("office", "a: A\nb: B"),
    ("office", "c: C\nd: D"),
    ("office", "e: E"),
)


_Arguments = tuple[dict[str, list[object]], dict[str, object], object]


class DeliveryTests(unittest.TestCase):
    """The public result and the order of attempted deliveries both matter."""

    def _read_comparison(self, readme: str) -> tuple[list[str], int]:
        """Split the side by side example into its rows and column width."""
        comparison = readme.split("```python\n", 1)[1].split("```", 1)[0]
        header, *rows = comparison.splitlines()
        width = header.index("# After")

        return rows, width

    def test_readme_examples(self) -> None:
        """The README starts with the fixture and preserves every delivery trace."""
        root = pathlib.Path(__file__).parents[1]
        readme = (root / "README.md").read_text(encoding="utf-8")
        example = root / "documentation" / "examples" / "alerts.py"
        before = _SOURCE.read_text(encoding="utf-8").splitlines()
        after = example.read_text(encoding="utf-8").splitlines()
        rows, width = self._read_comparison(readme)
        self.assertEqual(
            rows,
            [
                f"{left:<{width}}{right}".rstrip()
                for left, right in itertools.zip_longest(before, after, fillvalue="")
            ],
        )

        send_alerts = runpy.run_path(str(example))["send_alerts"]

        for args, failure in check._scenarios("alerts"):
            with self.subTest(args=args, failure=failure):
                self.assertEqual(
                    check._outcome(send_alerts, args, failure),
                    check._outcome(_SEND_ALERTS, args, failure),
                )

    def test_original_matrix(self) -> None:
        """Preserve both original comparison matrices."""
        self.assertEqual(len(tuple(check._scenarios("alerts"))), 101)
        self.assertEqual(len(tuple(check._scenarios("booking"))), 192)

    def test_limit_and_delivery(self) -> None:
        """Exercise missing limits, final partial chunks and a failed second send."""
        outcomes = tuple(
            check._outcome(_SEND_ALERTS, args, failure)
            for args, failure in check._delivery_cases()
        )
        self.assertEqual(
            outcomes,
            (
                (int, 0, ()),
                (int, 0, ()),
                (KeyError, ("limit",), ()),
                (int, 5, _CALLS),
                (RuntimeError, ("callback failed",), _CALLS[:2]),
            ),
        )

    def test_negative_controls(self) -> None:
        """The expanded cases reject premature lookup, reordered calls and retries."""

        def eager(*args: object) -> object:
            batch, config, send = cast("_Arguments", args)
            config["limit"]

            return _SEND_ALERTS(batch, config, send)

        def reverse(*args: object) -> object:
            batch, config, send = cast("_Arguments", args)

            return _SEND_ALERTS(dict(batch, events=batch["events"][::-1]), config, send)

        def retry(*args: object) -> object:
            batch, config, send = cast("_Arguments", args)

            try:
                return _SEND_ALERTS(batch, config, send)
            except RuntimeError:
                return _SEND_ALERTS(batch, config, send)

        for fault in (eager, reverse, retry):
            with self.subTest(fault=fault.__name__):
                self.assertTrue(
                    any(
                        check._outcome(_SEND_ALERTS, args, failure)
                        != check._outcome(fault, args, failure)
                        for args, failure in check._delivery_cases()
                    )
                )


if __name__ == "__main__":
    unittest.main()
