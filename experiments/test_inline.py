"""Run each helper before and after inlining, on inputs that take every path."""

import types
import unittest
from collections.abc import Callable
from typing import cast

from inline import Unsupported, inline

_CALLER = """
def caller(item, log):
    found = _helper(item, log)
    log.append(("found", found))
    return found
"""

# Every helper reads ``item`` and writes what it did to ``log``.
_HELPERS = types.MappingProxyType(
    {
        "guards before a result": """
    if item is None:
        return "missing"
    if not item:
        return "empty"
    log.append("counted")
    return len(item)
""",
        "a success before a raise": """
    size = len(item or ())
    if size:
        return size
    raise LookupError(item)
""",
        "a search in one loop": """
    for value in item or ():
        log.append(value)
        if value == 2:
            return value
    log.append("exhausted")
    return "default"
""",
        "a search that may find nothing": """
    for value in item or ():
        if value == 2:
            return value
""",
        "a search in nested loops": """
    for row in (item or (), (2, 9)):
        log.append("row")
        for value in row:
            if value == 3:
                continue
            if value == 2:
                return row, value
            log.append(value)
        log.append("next")
    return None
""",
        "a while loop that climbs": """
    value = len(item or ())
    while value:
        if value == 1:
            return "one"
        log.append(value)
        value -= 1
    return "none"
""",
        "an endless loop": """
    pending = list(item or ())
    while True:
        if not pending:
            return log
        value = pending.pop()
        if value == 3:
            continue
        log.append(value)
""",
        "a handler that returns": """
    try:
        first = item[0]
    except IndexError:
        return "empty"
    except TypeError:
        raise ValueError("not a sequence")
    log.append("first")
    return first
""",
        "a handler that carries on": """
    try:
        return item[0]
    except IndexError:
        log.append("empty")
    except TypeError:
        raise ValueError("not a sequence")
    return "default"
""",
        "a cleanup after every return": """
    try:
        log.append("open")
        if not item:
            return "empty"
        return item[1]
    except IndexError:
        return "short"
    finally:
        log.append("close")
""",
        "a raise in the else": """
    try:
        first = item[0]
    except IndexError:
        return "empty"
    else:
        raise RuntimeError(first)
""",
        "a return through a loop and a finally": """
    for value in item or ():
        try:
            if value == 2:
                return value
            log.append(value)
        finally:
            log.append("checked")
    return "default"
""",
        "a match without a default": """
    match item:
        case None:
            return "none"
        case [first, *rest] if first == 1:
            log.append(rest)
            return first
        case []:
            log.append("empty")
            return "empty"
    log.append("other")
    return "other"
""",
    }
)
_ITEMS = (None, (), (1,), (2,), (3,), (1, 2), (3, 2), (1, 3, 9), (9, 8))


def _run(source: str, item: object) -> tuple[str, str]:
    """Compare the result, the error and every effect in order."""
    namespace: dict[str, object] = {}
    exec(source, namespace)  # noqa: S102 - the sources are in this file
    log: list[object] = []

    try:
        caller = cast("Callable[[object, list[object]], object]", namespace["caller"])
        result = caller(item, log)
    except Exception as error:  # noqa: BLE001 - failures have to match too
        result = type(error), error.args

    return repr(result), repr(log)


class RewriteTests(unittest.TestCase):
    """The rewrites have to be right before a boundary means anything."""

    def test_keeps_behavior(self) -> None:
        """Each path gives the same result and does the same things in order."""
        for name, body in _HELPERS.items():
            reference = f"{_CALLER}\n\ndef _helper(item, log):{body}"
            source, expected = inline(reference)
            self.assertNotIn("_helper", source, name)
            self.assertEqual(expected["_helper"][0], 2, name)
            self.assertIn(
                "log.append(('found'", source.splitlines()[expected["_helper"][1]]
            )

            for item in _ITEMS:
                with self.subTest(name, item=item):
                    self.assertEqual(_run(reference, item), _run(source, item))

    def test_leaves_loops_with_break_and_else(self) -> None:
        """Code after a search belongs in ``else``, where a result skips it."""
        for name, words in (
            ("a search in one loop", {"for", "break", "else"}),
            ("a search in nested loops", {"for", "break", "else", "continue"}),
        ):
            source, _ = inline(f"{_CALLER}\n\ndef _helper(item, log):{_HELPERS[name]}")
            self.assertLessEqual(words, set(source.replace(":", " ").split()), name)

    def test_refuses_what_it_cannot_keep(self) -> None:
        """A wrong boundary is worse than a missing case."""
        for name, body in (
            (
                "two paths carry on",
                "if item:\n        if log:\n            return 1\n    log.append(2)",
            ),
            (
                "a loop that already breaks",
                "for x in item:\n        if x:\n            break\n        return x",
            ),
            ("a clash with the caller", "found = 1\n    log = [found]\n    return log"),
        ):
            with self.subTest(name), self.assertRaises(Unsupported):
                inline(f"{_CALLER}\n\ndef _helper(item, log):\n    {body}\n")

    def test_refuses_to_lose_code(self) -> None:
        """A cache or a second helper would vanish along with the definition."""
        caller = "def caller(item):\n    found = _find(item)\n    return _size(found)\n"
        size = "def _size(item):\n    total = len(item)\n    return total\n"

        for name, source in (
            ("decorator", "@lru_cache()\ndef _find(item):\n    return load(item)\n"),
            (
                "inner call",
                "def _find(item):\n    if _size(item):\n        return item\n" + size,
            ),
        ):
            with self.subTest(name), self.assertRaises(Unsupported):
                inline(f"{caller}\n\n{source}")

    def test_refuses_parameters_that_no_argument_matches(self) -> None:
        """Inlining would leave a parameter without the value it had."""
        for name, call, helper in (
            ("positional", "_find(item)", "def _find(*items):\n    return items"),
            ("keyword", "_find(key=item)", "def _find(**items):\n    return items"),
            (
                "method without self",
                "self._find()",
                "class Finder:\n    def _find():\n        return load()",
            ),
        ):
            source = f"def caller(self, item):\n    return {call}\n\n\n{helper}\n"

            with self.subTest(name), self.assertRaises(Unsupported):
                inline(source)

    def test_allows_a_parameter_of_a_nested_function(self) -> None:
        """``name`` belongs to the lambda, whatever the caller calls ``name``."""
        source, _ = inline(
            "def caller(items):\n    name = 'a'\n    found = _sort(items)\n"
            "    return name, found\n\n\n"
            "def _sort(items):\n    copied = list(items)\n"
            "    return sorted(copied, key=lambda name: -name)\n"
        )
        namespace: dict[str, object] = {}
        exec(source, namespace)  # noqa: S102 - the source is above
        caller = cast("Callable[[object], object]", namespace["caller"])
        self.assertEqual(caller((1, 2)), ("a", [2, 1]))

    def test_holds_a_result_that_the_caller_only_checks(self) -> None:
        """The name comes from the reference, never from the linter."""
        source, expected = inline(
            "# inline: _is_private => private\n"
            "def names(items):\n"
            "    output = []\n"
            "    for item in items:\n"
            "        if _is_private(item):\n"
            "            continue\n"
            "        output.append(item)\n"
            "    return output\n\n\n"
            "def _is_private(name):\n"
            "    base = name.split('.')[-1]\n"
            "    return base.startswith('_')\n"
        )
        self.assertEqual(expected, {"_is_private": [4, 6]})
        self.assertIn("if private:", source)
        namespace: dict[str, object] = {}
        exec(source, namespace)  # noqa: S102 - the source is above
        names = cast("Callable[[list[str]], list[str]]", namespace["names"])
        self.assertEqual(names(["a._b", "c"]), ["c"])


if __name__ == "__main__":
    unittest.main()
