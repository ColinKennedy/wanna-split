"""Verify alert behavior checks against the original and deliberate faults."""

import pathlib
import runpy
import unittest

import check

_SOURCE = pathlib.Path(__file__).parent / "cases" / "alerts" / "source.py"
_SEND_ALERTS = runpy.run_path(str(_SOURCE))["send_alerts"]
_CALLS = (
    ("office", "a: A\nb: B"),
    ("office", "c: C\nd: D"),
    ("office", "e: E"),
)


class DeliveryTests(unittest.TestCase):
    """The public result and the order of attempted deliveries both matter."""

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

        def eager(batch, config, send):
            config["limit"]
            return _SEND_ALERTS(batch, config, send)

        def reverse(batch, config, send):
            return _SEND_ALERTS(dict(batch, events=batch["events"][::-1]), config, send)

        def retry(batch, config, send):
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
