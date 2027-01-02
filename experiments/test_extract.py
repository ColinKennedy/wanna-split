"""Check the extractor, prove that it notices mistakes and try wanna-split's suggestions.

A check that never fails says nothing, so the tests also break the interfaces of
ranges that are known to work and expect somebody to complain.
"""

import collections
import collections.abc
import concurrent.futures
import json
import re
import types
import unittest

import check_extraction
import extract
from extract import Operation
from inline import ROOT, recovery_cases

_CLI = ("cargo", "run", "--quiet", "-p", "wanna-split", "--")

# Each one says what is wrong with the interface of some lines of ``f``.
_WRONG = types.MappingProxyType(
    {
        "missing input": (
            "def f(a):\n    b = a + 1\n    return b",
            Operation(2, 2, (), ("b",)),
            "reads a",
        ),
        "missing output": (
            "def f(a):\n    b = a + 1\n    return b",
            Operation(2, 2, ("a",), ()),
            "sets b, which is read later",
        ),
        "missing output that still has an old value": (
            "def f(a):\n    b = 0\n    b = a + 1\n    return b",
            Operation(3, 3, ("a",), ()),
            "sets b, which is read later",
        ),
        "old value lost on one path": (
            "def f(a):\n    b = 0\n    if a:\n        b = 1\n    return b",
            Operation(3, 4, ("a",), ("b",)),
            "b may have no value to return",
        ),
        "value from an earlier pass": (
            (
                "def f(a):\n    n = 0\n    for x in a:\n        n = n + x\n"
                "        print(x)"
            ),
            Operation(4, 4, ("n", "x"), ()),
            "sets n, which is read later",
        ),
        "input without a value": (
            "def f(a):\n    if a:\n        b = 1\n    c = a and b\n    return c",
            Operation(4, 4, ("a", "b"), ("c",)),
            "b may have no value to pass in",
        ),
        "value read by a handler": (
            (
                "def f(a):\n    n = 0\n    try:\n        n = 1\n        a()\n"
                "    except OSError:\n        print(n)"
            ),
            Operation(4, 5, ("a",), ()),
            "sets n, which is read after an error",
        ),
        "deleted for the code that follows": (
            "def f(a):\n    del a\n    return a",
            Operation(2, 2, ("a",), ()),
            "deletes a",
        ),
        "variable of a nested function": (
            "def f(a):\n    g = lambda: a\n    a = 2\n    return g()",
            Operation(3, 3, (), ("a",)),
            "a changes while a nested function shares it",
        ),
        "frame of the caller": (
            "def f(a):\n    b = sys._getframe(1)\n    return b",
            Operation(2, 2, (), ("b",)),
            "_getframe depends on the calling function",
        ),
        "output of a range that returns": (
            "def f(a):\n    b = a\n    return b",
            Operation(2, 3, ("a",), ("b",)),
            "returns from the function but also has the output b",
        ),
        "needless input": (
            "def f(a, b):\n    c = a\n    return c, b",
            Operation(2, 2, ("a", "b"), ("c",)),
            "does not need the input b",
        ),
        "needless output": (
            "def f(a):\n    b = a\n    c = b\n    return c",
            Operation(2, 3, ("a",), ("b", "c")),
            "nothing reads the output b",
        ),
        "folder that only the helper holds": (
            (
                "def f(a):\n    b = tempfile.TemporaryDirectory()\n"
                "    c = a.join(b.name)\n    a.open(c)"
            ),
            Operation(2, 3, ("a",), ("c",)),
            "b cleans up as soon as the helper returns",
        ),
        "builtin that reads the variables of its caller": (
            "def f(a):\n    b = locals()\n    return b, a",
            Operation(2, 2, (), ("b",)),
            "locals depends on the calling function",
        ),
    }
)
# More names than one byte can count, which changes the shape of an instruction.
_MANY_NAMES = "\n".join(f"    a.b{number}()" for number in range(300))
_RIGHT = types.MappingProxyType(
    {
        "comprehension with the name of a local": (
            "def f(a):\n    x = 1\n    b = [x for x in a]\n    return b, x",
            Operation(3, 3, ("a",), ("b",)),
        ),
        "old value kept on one path": (
            "def f(a):\n    b = 0\n    if a:\n        b = 1\n    return b",
            Operation(3, 4, ("a", "b"), ("b",)),
        ),
        "with that lets errors through": (
            (
                "def f(a):\n    with open(a) as file:\n        b = file.read()\n"
                "    return b"
            ),
            Operation(2, 3, ("a",), ("b",)),
        ),
        "key that is used up right away": (
            (
                "def f(a, n):\n    b = sorted(a, key=lambda x: x + n)\n    n = 2\n"
                "    return b, n"
            ),
            Operation(2, 2, ("a", "n"), ("b",)),
        ),
        "loop with two copies of its exit": (
            (
                "def f(a):\n    n = 0\n    while a:\n        if n > a:\n            break\n"
                "        n = n + a.pop()\n    return n"
            ),
            Operation(2, 6, ("a",), ("n",)),
        ),
        "two statements on one line": (
            "def f(a):\n    b = a; c = b\n    return c",
            Operation(2, 2, ("a",), ("c",)),
        ),
        "generator": (
            "def f(a):\n    b = a + 1\n    yield b",
            Operation(2, 2, ("a",), ("b",)),
        ),
        "import that only an annotation mentions": (
            (
                "def f(a):\n    a.b: m.M = None\n    import m\n"
                "    a.b = m.M(a)\n    return a"
            ),
            Operation(3, 4, ("a",), ()),
        ),
        "folder that the caller holds as well": (
            (
                "def f(a):\n    b = tempfile.TemporaryDirectory()\n"
                "    c = a.join(b.name)\n    a.open(c)\n    return b"
            ),
            Operation(2, 3, ("a",), ("b", "c")),
        ),
        "folder that lasts as long as the function": (
            (
                "def f(a):\n    a.b()\n    c = tempfile.TemporaryDirectory()\n"
                "    a.open(c.name)"
            ),
            Operation(3, 4, ("a",), ()),
        ),
        "super in a class that moves along": (
            (
                "def f(a):\n    class B(a.C):\n        def g(self):\n"
                "            return super().g()\n    b = B()\n    return b"
            ),
            Operation(2, 5, ("a",), ("b",)),
        ),
        "method with the name of a builtin": (
            "def f(a):\n    b = a.exec()\n    return b",
            Operation(2, 2, ("a",), ("b",)),
        ),
        "name that only dead code reads": (
            "def f(a):\n    b = a()\n    a(b)\n    return a\n    print(b)",
            Operation(2, 3, ("a",), ()),
        ),
        "range in a function with many names": (
            f"def f(a):\n{_MANY_NAMES}\n    c = a.d\n    a.e(c)\n    return c",
            Operation(302, 303, ("a",), ("c",)),
        ),
    }
)
_REFUSED = types.MappingProxyType(
    {
        "half a statement": ("def f(a):\n    if a:\n        a()", 2, 2, "whole"),
        "two blocks": (
            "def f(a):\n    if a:\n        a()\n    a.b()",
            3,
            4,
            "whole",
        ),
        "elif": (
            "def f(a):\n    if a:\n        a()\n    elif a.b:\n        a.b()",
            4,
            5,
            "whole",
        ),
        "block on the line of its else": (
            "def f(a):\n    if a:\n        a()\n    else: a.b()",
            4,
            4,
            "whole",
        ),
        "break": ("def f(a):\n    for x in a:\n        break", 3, 3, "loop"),
        "some paths return": (
            "def f(a):\n    if a:\n        return 1\n    a()",
            2,
            3,
            "carries on",
        ),
        "yield": ("def f(a):\n    yield a", 2, 2, "suspends"),
        "global": ("def f(a):\n    global g\n    g = a", 3, 3, "global"),
        "code that never runs": ("def f(a):\n    return a\n    a()", 3, 3, "ever runs"),
    }
)


class InterfaceTests(unittest.TestCase):
    """Judge interfaces without running anything."""

    def test_wrong(self) -> None:
        """Say which name is the trouble and why."""
        for name, (source, operation, text) in _WRONG.items():
            with self.subTest(name):
                problems = extract._find_problems(source, "f", operation)
                self.assertIn(text, "; ".join(problem.text for problem in problems))

    def test_right(self) -> None:
        """Accept an exact interface and find the same one alone."""
        for name, (source, operation) in _RIGHT.items():
            with self.subTest(name):
                self.assertEqual(extract._find_problems(source, "f", operation), ())
                found = extract.find_interface(
                    source, "f", operation.start, operation.end
                )
                self.assertEqual(found, (operation.inputs, operation.outputs, False))

    def test_refused(self) -> None:
        """Never write a program for lines that cannot become a function."""
        for name, (source, start, end, text) in _REFUSED.items():
            with self.subTest(name), self.assertRaisesRegex(extract.Refused, text):
                extract.find_interface(source, "f", start, end)


class WritingTests(unittest.TestCase):
    """Compare whole programs, because the placement of a helper matters."""

    def _assert_written(
        self, source: str, name: str, operations: tuple[Operation, ...], expected: str
    ) -> None:
        written = extract.extract(source, name, operations)
        self.assertEqual(written.split(), expected.split())

    def test_calls(self) -> None:
        """Assign two outputs, call for an effect and return a final result."""
        self._assert_written(
            "def f(a):\n    b = a\n    c = a\n    print(b)\n    if c:\n"
            "        return b\n    return c",
            "f",
            (
                Operation(2, 3, ("a",), ("b", "c")),
                Operation(4, 4, ("b",), ()),
                Operation(5, 7, ("c", "b"), ()),
            ),
            "def f(a):\n b, c = _lines_2_3(a)\n _lines_4_4(b)\n"
            " return _lines_5_7(c, b)\n"
            "def _lines_2_3(a):\n b = a\n c = a\n return (b, c)\n"
            "def _lines_4_4(b):\n print(b)\n"
            "def _lines_5_7(c, b):\n if c:\n return b\n return c",
        )

    def test_early_result(self) -> None:
        """The caller returns what it gets, if it is told to or if it is not None."""
        source = (
            "def f(a):\n    if a:\n        if a.b:\n            return{}\n"
            "        if a.c:\n            return 2\n    return 3"
        )
        operation = Operation(3, 6, ("a",), ())
        self._assert_written(
            source.format(""),
            "f",
            (operation._replace(early=extract._Early("result", "is_done")),),
            "def f(a):\n if a:\n is_done, result = _lines_3_6(a)\n"
            " if is_done:\n return result\n return 3\n"
            "def _lines_3_6(a):\n if a.b:\n return (True, None)\n"
            " if a.c:\n return (True, 2)\n return (False, None)",
        )
        self._assert_written(
            source.format(" 1"),
            "f",
            (operation._replace(early=extract._Early("result", None)),),
            "def f(a):\n if a:\n result = _lines_3_6(a)\n"
            " if result is not None:\n return result\n return 3\n"
            "def _lines_3_6(a):\n if a.b:\n return 1\n if a.c:\n return 2",
        )

    def test_children(self) -> None:
        """A child belongs in the helper of its parent."""
        child = Operation(2, 2, ("a",), ("b",))
        self._assert_written(
            "def f(a):\n    b = a\n    c = b\n    return c",
            "f",
            (Operation(2, 3, ("a",), ("c",), (child,)),),
            "def f(a):\n c = _lines_2_3(a)\n return c\n"
            "def _lines_2_2(a):\n b = a\n return b\n"
            "def _lines_2_3(a):\n b = _lines_2_2(a)\n c = b\n return c",
        )

    def test_method(self) -> None:
        """Private attributes keep the name that the class gave them."""
        self._assert_written(
            "class A:\n    def f(self):\n        b = self.__c\n        return b",
            "A.f",
            (Operation(3, 3, ("self",), ("b",)),),
            "class A:\n def f(self):\n b = _lines_3_3(self)\n return b\n"
            "def _lines_3_3(self):\n b = self._A__c\n return b",
        )

    def test_nested_function(self) -> None:
        """A helper has to see the variables of the function around it."""
        self._assert_written(
            "def g(a):\n    def f():\n        b = a\n        return b\n    return f",
            "g.f",
            (Operation(3, 3, (), ("b",)),),
            "def g(a):\n def _lines_3_3():\n b = a\n return b\n"
            "def f():\n b = _lines_3_3()\n return b\n return f",
        )


class CaseTests(unittest.TestCase):
    """Run the recovery cases, which only talk to fakes."""

    def test_faults(self) -> None:
        """Every dropped name is noticed, and nothing slips past the static check."""
        counts: collections.Counter[tuple[str, str]] = collections.Counter()

        with concurrent.futures.ProcessPoolExecutor(8) as pool:
            for found, missed in pool.map(_try_faults, recovery_cases()):
                counts.update(found)
                self.assertEqual(missed, ())

        for kind in ("input", "output"):
            self.assertEqual(counts[kind, "static"], counts[kind, "tried"])

        for kind in ("input", "output", "shift", "swap"):
            with self.subTest(kind):
                self.assertGreater(counts[kind, "behavior"], 0)

        self.assertGreater(counts["shift", "static"], 0)

    def test_author_ranges(self) -> None:
        """Every range that an author chose can move without a change."""
        outcome = check_extraction._check_boundaries()
        self.assertGreater(outcome.total, 0)
        self.assertEqual((outcome.failures, outcome.refusals), ((), ()))

    def test_suggestions(self) -> None:
        """So can every range that wanna-split suggests, with the interface it reports."""
        outcome = check_extraction._check_suggestions(_CLI)
        self.assertEqual((outcome.failures, outcome.refusals), ((), ()))
        paths = tuple(
            ROOT / case / name
            for case in recovery_cases()
            for name in ("source.py", "reference.py")
        )

        for suggestion in extract.suggest(_CLI, paths):
            with self.subTest(path=suggestion.path):
                self.assertEqual(extract._check(suggestion), ())


def _sabotage(
    operation: Operation,
) -> collections.abc.Iterator[tuple[str, Operation]]:
    """Damage an interface in every way that a planner could get it wrong."""
    for name in operation.inputs:
        inputs = tuple(item for item in operation.inputs if item != name)

        yield "input", operation._replace(inputs=inputs)

    for name in operation.outputs:
        outputs = tuple(item for item in operation.outputs if item != name)

        yield "output", operation._replace(outputs=outputs)

    for first, last in ((1, 1), (-1, -1), (1, 0), (0, -1), (-1, 0), (0, 1)):
        start, end = operation.start + first, operation.end + last

        yield "shift", operation._replace(start=start, end=end)


def _is_wrong(source: str, name: str, operation: Operation) -> bool:
    try:
        problems = extract._find_problems(source, name, operation)
    except extract.Refused:
        return True

    return any(problem.harmful for problem in problems)


def _try_faults(
    case: str,
) -> tuple[collections.Counter[tuple[str, str]], tuple[str, ...]]:
    """Count who notices each kind of fault in the ranges of one case.

    The second result lists the programs that behave differently although the
    static check had nothing to say about them.
    """
    directory = ROOT / case
    source = (directory / "source.py").read_text(encoding="utf8")
    name = check_extraction._name_entry_point(source)
    counts: collections.Counter[tuple[str, str]] = collections.Counter()
    candidates = []

    for start, end in json.loads((directory / "expected.json").read_text()).values():
        found = extract.find_interface(source, name, start, end)
        good = Operation(start, end, found.inputs, found.outputs)

        for kind, bad in _sabotage(good):
            is_wrong = _is_wrong(source, name, bad)
            counts[kind, "tried"] += 1
            counts[kind, "static"] += is_wrong

            try:
                code = extract.extract(source, name, (bad,))
            except extract.Refused:
                continue

            candidates.append((kind, str(bad), is_wrong, code))

        # Swapping both sides changes nothing, so only the helper is wrong.
        code = extract.extract(source, name, (good,))
        swapped = re.sub(r"return \((\w+), (\w+)\)\s*\Z", r"return (\2, \1)", code)

        if swapped != code:
            counts["swap", "tried"] += 1
            candidates.append(("swap", str(good), True, swapped))

    differences = check_extraction._find_differences(
        case, tuple(code for *_, code in candidates)
    )
    missed = []

    for (kind, text, is_wrong, _), difference in zip(
        candidates, differences, strict=True
    ):
        counts[kind, "behavior"] += bool(difference)

        if difference and not is_wrong:
            missed.append(f"{case} {kind} {text}: {difference}")

    return counts, tuple(missed)


if __name__ == "__main__":
    unittest.main()
