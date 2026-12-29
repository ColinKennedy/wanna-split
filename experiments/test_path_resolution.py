"""Compare the path operations of reviewed expand_paths rewrites with the Rez source."""

import ast
import functools
import pathlib
import unittest
from types import SimpleNamespace
from typing import cast
from unittest.mock import Mock, call

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from .holdout.rez import checks
else:
    from holdout.rez import checks

_PATH = pathlib.Path(__file__).parent / "holdout" / "rez" / "expand-paths" / "source.py"
_SOURCE = _PATH.read_text(encoding="utf8")
_ORIGINAL = compile(_SOURCE, str(_PATH), "exec")
_RELATIVE = ("x/../test.py", "/src")
_DIRECTORY_SEPARATOR = "/"


class PathResolutionTests(unittest.TestCase):
    """Guard the ordering and number of operations even when the result agrees."""

    def test_relative_path(self) -> None:
        """Join once before normalization and stop at the first failed operation."""
        self.assertEqual(check(_SOURCE), 10)
        calls = (
            call.isabs("x/../test.py"),
            call.isdir("/src"),
            call.join("/src", "x/../test.py"),
            call.normpath("/src/x/../test.py"),
            call.exists("/src/test.py"),
            call.isfile("/src/test.py"),
        )

        for failure, count in (("", 6), ("join", 3), ("normpath", 4)):
            with self.subTest(failure=failure):
                result, trace, _ = checks._observe(
                    _expand_case(), (_RELATIVE, failure), _ORIGINAL
                )
                self.assertEqual(trace, calls[:count])

                if failure:
                    self.assertEqual(result, ("raised", OSError, (failure,)))
                else:
                    self.assertEqual(result, ("returned", set, {"/src/test.py"}))

    def test_absolute_path(self) -> None:
        """An absolute file bypasses the bad fallback and all path arithmetic."""
        file = "/src/readme"
        result, trace, _ = checks._observe(_expand_case(), ((file, "/bad"), ""), _ORIGINAL)
        self.assertEqual(result, ("returned", set, {file}))
        self.assertEqual(
            trace, (call.isabs(file), call.exists(file), call.isfile(file))
        )

    def test_same_result_different_calls(self) -> None:
        """Duplicate checks and a missing join escape the original result checks."""
        for before, after in (
            (
                "if not os.path.isabs(path):",
                "os.path.isabs(path)\n    if not os.path.isabs(path):",
            ),
            (
                "os.path.join(fallback, path)",
                f"fallback + {_DIRECTORY_SEPARATOR!r} + path",
            ),
        ):
            with self.subTest(after=after):
                faulty = _SOURCE.replace(before, after, 1)
                self.assertEqual(checks._check("expand-paths", faulty), 8)

                with self.assertRaises(AssertionError):
                    check(faulty)


@functools.cache
def _expand_case() -> "checks._Case":
    """The path expansion check with traced arithmetic."""
    return checks._Case(
        "expand_paths",
        _prepare,
        tuple((args, "") for args in checks._case_table()["expand-paths"].scenarios)
        + ((_RELATIVE, "join"), (_RELATIVE, "normpath")),
    )


def _prepare(
    events: Mock, args: tuple[str, ...], failure: str
) -> "checks._Prepared":
    """Trace path arithmetic alongside the existing fake filesystem calls."""
    prepared, bindings, state = checks._expand(events, *args)
    path = cast("SimpleNamespace", bindings["os"]).path

    for name in ("isabs", "join", "normpath"):
        operation = getattr(events, name)
        operation.side_effect = (
            OSError(name) if name == failure else getattr(path, name)
        )
        setattr(path, name, operation)

    return prepared, bindings, state




def check(source: str) -> int:
    """Execute an inspected module and require identical results, exceptions and calls."""
    tree = ast.parse(source)

    if any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)):
        raise ValueError("Unexpected import in expand_paths rewrite")

    candidate = compile(tree, "<expand_paths rewrite>", "exec")

    for scenario in _expand_case().scenarios:
        expected = checks._observe(_expand_case(), scenario, _ORIGINAL)
        actual = checks._observe(_expand_case(), scenario, candidate)

        if actual != expected:
            raise AssertionError(f"{scenario!r}: expected {expected!r}, got {actual!r}")

    return len(_expand_case().scenarios)


if __name__ == "__main__":
    unittest.main()
