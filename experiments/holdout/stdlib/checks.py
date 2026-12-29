"""Compare reviewed rewrites with frozen CPython 3.13.17 excerpts.

Run this file directly to test the checks themselves. The checks execute Python
code with local permissions. Only give them source that has been reviewed.
"""

import ast
import difflib
import inspect
import pathlib
import posixpath
import types
import unittest
import urllib.parse
from collections.abc import Iterable, Iterator
from typing import Protocol, cast

_ROOT = pathlib.Path(__file__).resolve().parent
_TARGETS = types.MappingProxyType(
    {
        "common-path": (posixpath, "commonpath"),
        "docstring": (inspect, "cleandoc"),
        "matches": (difflib, "get_close_matches"),
        "url-join": (urllib.parse, "urljoin"),
    }
)


class _Function(Protocol):
    def __call__(self, *args: object) -> object: ...


class _CheckTests(unittest.TestCase):
    """Prove the controls work without reading or executing any model output."""

    def test_originals(self) -> None:
        """Each original agrees with a fresh copy of itself."""
        for slug in _TARGETS:
            with self.subTest(slug=slug):
                source = (_ROOT / slug / "source.py").read_text(encoding="utf8")
                self.assertGreaterEqual(_check(slug, source), 6)

    def test_negative_controls(self) -> None:
        """Detect changed callback order, whitespace, score thresholds and URL rules."""
        for slug, before, after in (
            (
                "common-path",
                "map(os.fspath, paths)",
                "map(os.fspath, reversed(tuple(paths)))",
            ),
            ("docstring", "expandtabs()", "expandtabs(2)"),
            ("matches", "s.ratio() >= cutoff", "s.ratio() > cutoff"),
            ("matches", "n must be > 0", "incorrect error"),
            (
                "matches",
                "result = []",
                "result = []\n    if isinstance(possibilities, list): possibilities.sort()",
            ),
            ("url-join", "query = bquery", "query = ''"),
        ):
            with self.subTest(slug=slug):
                source = (_ROOT / slug / "source.py").read_text(encoding="utf8")

                with self.assertRaisesRegex(AssertionError, "scenario"):
                    _check(slug, source.replace(before, after))


def _load(slug: str, source: str) -> "_Function":
    """Supply the module globals available to the excerpt, excluding its entry point."""
    module, name = _TARGETS[slug]
    tree = ast.parse(source)

    if any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)):
        raise AssertionError(f"{slug} introduced an import")

    environment = vars(module).copy()
    environment.pop(name, None)
    exec(compile(tree, f"<{slug}>", "exec"), environment)  # noqa: S102 - reviewed modules only

    if not inspect.isfunction(environment.get(name)):
        raise AssertionError(f"{slug} is missing function {name}")

    return cast("_Function", environment[name])


def _interface(function: "_Function") -> tuple[object, ...]:
    """Preserve parameter names, calling convention and typed defaults."""
    return tuple(
        (param.name, param.kind, type(param.default), param.default)
        for param in inspect.signature(function).parameters.values()
    )


def _paths(events: list[object]) -> Iterator[tuple[object, ...]]:
    """Exercise path-like callbacks in a one-shot iterable, including failure."""

    class Path:
        def __init__(self, value: str | None) -> None:
            self.value = value

        def __fspath__(self) -> str:
            events.append(self.value)

            if self.value is None:
                raise OSError("unavailable path")

            return self.value

    for paths in (
        [],
        ["."],
        ["", "relative"],
        ["one//two/./three", "one/two/", "one/./two/four"],
        ["a/../b", "a/../c"],
        ["//α/β", "/α/γ", "/α/δ"],
        ["/a", "/ab"],
        ["relative", "/absolute"],
        [b"/a/\xff/x", b"/a/\xff/y"],
        [b"/a", "/a"],
        ["a", None],
    ):
        yield (paths,)

    yield (map(Path, ("home/a", "home/b", "home/c")),)

    yield (map(Path, ("first", None, "unreachable")),)


def _docs() -> Iterator[tuple[object, ...]]:
    """Cover uneven indentation, blank lines, tabs and non-ASCII whitespace."""
    for doc in (
        "",
        "    ",
        "\n\n",
        "   first only  ",
        "    first\n  second\n   third\n",
        "\n\tfirst\n\t\tsecond\n\n",
        "header\n  second\nzero\n",
        "first\n   \n   ",
        "\n  a\r\n   b\r\n",
        "\n  café\n   αβ\n  \u00a0space",
        "\u2003first\n\u2003second",
        b"byte string",
        None,
    ):
        yield (doc,)


def _matches(events: list[object]) -> Iterator[tuple[object, ...]]:
    """Include score ties, duplicate entries and validation before iteration."""
    yield ("appel", ["ape", "apple", "peach", "puppy"])

    yield ("x", [])

    yield ("", ["", " ", "a"])

    yield ("café", ["cafe", "café", "cafés"], 1)

    yield (b"abc", [b"ab", b"abc", b"ac"], 2, 0.0)

    yield ("aa", ["ab", "ba", "aa", "aa", "ca"], 3, 0.5)

    yield ("aa", ["aa", "bb", "aa"], 4, 1.0)

    yield ("ab", ["aa", "bb", "ac"], 2, 0.5)

    yield ("x", ["x"], -1, 2)

    yield ("x", ["x"], 1, -0.1)

    yield ("x", ["x"], 1, 1.1)

    def possibilities() -> Iterator[str]:
        for item in ("s", "sun", "summer"):
            events.append(item)

            yield item

    yield ("sun", possibilities(), 0)

    yield ("sun", possibilities(), 1)


def _urls() -> Iterator[tuple[object, ...]]:
    """Resolve URL references without making any network requests."""
    base = "https://example.org/a/b;c?old=1#previous"

    for link in (
        "",
        "file",
        "../",
        ".",
        "..",
        "../../../../root",
        "a//b",
        "/a//b",
        "//other.example.org/z",
        "mailto:name@example.org",
        "http://other.example.org",
        "?new=2",
        "#section",
        ";params",
        "café/東京",
        "http://[invalid",
        b"mixed",
    ):
        yield base, link

    yield "", "plain"

    yield base, "page#fragment", False

    yield "https://example.org/folder/", "item"

    yield "https://example.org", "."

    yield b"https://example.org/a/b", b"../c"

    yield b"https://example.org/a/b", b"\xff"


def _observe(
    slug: str, function: "_Function"
) -> Iterator[tuple[object, ...]]:
    """Observe typed results or exceptions, input mutation and callback order."""
    events: list[object] = []
    cases = {
        "common-path": _paths(events),
        "docstring": _docs(),
        "matches": _matches(events),
        "url-join": _urls(),
    }

    for args in cases[slug]:
        events.clear()

        try:
            result = function(*args)
        except (AttributeError, TypeError, OSError, ValueError) as error:
            outcome: tuple[object, ...] = ("raised", type(error), error.args)
        else:
            outcome = ("returned", type(result), result)

        lists = tuple(tuple(arg) for arg in args if isinstance(arg, list))

        yield outcome, lists, tuple(events)


def _count_matches(
    pairs: Iterable[tuple[object, object]], slug: str
) -> int:
    """Count the scenarios and stop at the first difference."""
    count = 0

    for count, (expected, actual) in enumerate(pairs, 1):
        if expected != actual:
            raise AssertionError(
                f"{slug} scenario {count} expected {expected!r}, got {actual!r}"
            )

    return count


def _compare_scenarios(
    candidate: "_Function", original: "_Function", slug: str
) -> int:
    """Require matching observations and count them."""
    pairs = zip(_observe(slug, original), _observe(slug, candidate), strict=True)
    count = _count_matches(pairs, slug)

    return count


def _check(slug: str, source: str) -> int:
    """Check one reviewed module and return the number of matching scenarios."""
    if slug not in _TARGETS:
        raise ValueError(f"No behavior checks for {slug!r}")

    reference = (_ROOT / slug / "source.py").read_text(encoding="utf8")
    original = _load(slug, reference)
    candidate = _load(slug, source)

    if _interface(original) != _interface(candidate):
        raise AssertionError(
            f"{slug} expected {inspect.signature(original)}, got {inspect.signature(candidate)}"
        )

    count = _compare_scenarios(candidate, original, slug)

    return count


if __name__ == "__main__":
    unittest.main()
