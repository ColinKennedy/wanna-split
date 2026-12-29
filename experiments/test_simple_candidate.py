"""Compare the reviewed locator strategies at the widget interface."""

import hashlib
import json
import re
import unittest
from pathlib import Path
from types import SimpleNamespace

_REVISIONS = Path(__file__).parent / "results" / "colin-kennedy" / "revisions.json"
_CASES = (
    ("object_name", ""),
    ("object_name", "qt_private"),
    ("object_name", "confirm"),
    ("accessible", ""),
    ("accessible", "Save 1"),
    ("text", ""),
    ("text", "Page 1"),
    ("text", "Page ٢"),
    ("text", "Save"),
    ("other", "Fallback"),
)


def _reviewed_programs(pair: dict) -> tuple:
    """Only compile the exact source and two edits reviewed for this comparison."""
    prompt = pair["baselineRequest"]
    source = prompt[prompt.index("def _simple_candidate(") :]
    versions = source, pair["versions"]["unaided"], pair["versions"]["guided"]
    if tuple(hashlib.sha256(text.encode()).hexdigest() for text in versions) != (
        "e61f5a63afdcf890c0edf0456960d019911e1de564c8df70dc7db7028f443b5e",
        "bc226564a6d2ff1b2dea10bb4ec95ab8f2bb6ef1ec2b6bb26a21564a53b455c1",
        "a3ec44ed8391d084f5f3a7edeea31016a07a735137c5588c89b8055a1411c789",
    ):
        raise ValueError("Review the locator examples before executing them.")
    return tuple(compile(text, "locators.py", "exec") for text in versions)


def _observe(program, strategy: str, value: str, fail_at: int = 0) -> tuple:
    """Record the field order, rejection message and calls up to a failure."""
    calls = []

    def read(operation, result):
        calls.append(operation)
        if fail_at == len(calls):
            raise RuntimeError(operation)
        return result

    widget = SimpleNamespace(
        objectName=lambda: read("objectName", value),
        accessibleName=lambda: read("accessibleName", value),
    )
    namespace = {
        "__builtins__": {"tuple": tuple, "str": str},
        "Locator": dict,
        "Strategy": str,
        "_QWidget": object,
        "LOCATOR_VERSION": 1,
        "_QT_INTERNAL_PREFIX": "qt_",
        "_DIGIT": re.compile(r"\d"),
        "_class_of": lambda w: read("class", "Button"),
        "_static_text": lambda w: read("text", value),
    }
    exec(program, namespace)  # noqa: S102
    try:
        locator, why = namespace["_simple_candidate"](widget, strategy)
    except RuntimeError as exc:
        return tuple(calls), RuntimeError, exc.args
    fields = None if locator is None else tuple(locator.items())
    return tuple(calls), fields, why


class LocatorTests(unittest.TestCase):
    """The simplest rewrite of the locator case."""
    def test_each_strategy_preserves_results_and_failed_lookups(self) -> None:
        """Each strategy keeps its results and failed lookups."""
        (pair,) = json.loads(_REVISIONS.read_bytes())["trials"]["d56976"]
        original, *rewrites = _reviewed_programs(pair)
        checks = 0
        for strategy, value in _CASES:
            calls, _, _ = _observe(original, strategy, value)
            for failure in range(len(calls) + 1):
                with self.subTest(strategy=strategy, value=value, failure=failure):
                    expected = _observe(original, strategy, value, failure)
                    for program in rewrites:
                        self.assertEqual(
                            _observe(program, strategy, value, failure), expected
                        )
                    checks += 1
        self.assertEqual(checks, pair["checks"])
