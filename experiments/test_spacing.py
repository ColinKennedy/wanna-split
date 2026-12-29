"""Check the observable order of GoogleStyle.draw before and after extraction."""

import hashlib
import json
import unittest
from pathlib import Path
from types import SimpleNamespace


def _reviewed_examples() -> tuple[str, str]:
    """Allow only the two inspected, hand-written classes from the gallery."""
    path = Path(__file__).parent / "results" / "colin-kennedy" / "examples.json"
    versions = json.loads(path.read_bytes())["examples"]["8728ed"]["versions"]
    sources = versions["original"], versions["both"]
    if tuple(hashlib.sha256(s.encode()).hexdigest() for s in sources) != (
        "c6881e790099b52967709afcd7f5dd5a199d48b768af0fd72abbca82ab534108",
        "bf834dc8083d21ce6693638984840950a5a5681f4ec3582b136fe82c6541db46",
    ):
        raise ValueError("Review the GoogleStyle.draw fixtures before executing them.")
    return sources


_ORIGINAL, _EXTRACTED = _reviewed_examples()
_BLOCKS = ("first", "last")


def _observe(source: str, order: tuple[str, ...], fail_at: int = 0) -> tuple:
    """Observe setup, iteration, spacing and the mutated input even on failure."""
    calls = []

    def record(operation, argument):
        calls.append((operation, argument))
        if len(calls) == fail_at:
            raise RuntimeError(operation, argument)

    def length(blocks):
        record("len", len(blocks))
        return len(blocks)

    def iterate(blocks):
        record("enumerate", len(blocks))
        return enumerate(blocks)

    def spaces(count):
        record("range", count)
        return range(count)

    def lookup(name):
        def spacing():
            record("spacing", name)
            return 3

        return SimpleNamespace(draw=lambda info: [name], get_spacing=spacing)

    def limit(lines):
        record("limit", tuple(lines))
        return 2

    def header(lines):
        record("header", tuple(lines))
        return ["start"]

    def footer(lines):
        record("footer", tuple(lines))
        return ["end"]

    namespace = {
        "environment": SimpleNamespace(get_block_order=lambda name: order),
        "six": SimpleNamespace(moves=SimpleNamespace(range=spaces)),
        "len": length,
        "enumerate": iterate,
    }
    # Only the pinned hand-written fixtures and explicit negative controls run.
    exec(source, namespace)  # noqa: S102
    style = namespace["GoogleStyle"]
    style.name = "google"
    style._get_block = staticmethod(lookup)
    style.get_max_spacing = staticmethod(limit)
    style._get_header = staticmethod(header)
    style._get_footer = staticmethod(footer)
    info = {}
    try:
        result = style.draw(info)
    except RuntimeError as error:
        result = (type(error), error.args)
    return result, info, tuple(calls)


class SpacingTests(unittest.TestCase):
    """An unused assignment can still be an observable call."""

    def test_setup_runs_even_without_blocks(self) -> None:
        """Setup runs even when there are no blocks."""
        for source in (_ORIGINAL, _EXTRACTED):
            self.assertEqual(
                _observe(source, ()),
                (
                    ["start", "end"],
                    {"lines": []},
                    (
                        ("len", 0),
                        ("enumerate", 0),
                        ("header", ()),
                        ("footer", ("start",)),
                    ),
                ),
            )

    def test_measure_once_before_iteration_and_again_for_every_block(self) -> None:
        """Lengths are measured once up front and again per block."""
        body = ("first", "", "", "last")
        calls = (
            ("len", 2),
            ("enumerate", 2),
            ("len", 2),
            ("limit", ("first",)),
            ("spacing", "first"),
            ("range", 2),
            ("len", 2),
            ("header", body),
            ("footer", ("start", *body)),
        )
        info = {"lines": list(_BLOCKS)}
        for source in (_ORIGINAL, _EXTRACTED):
            self.assertEqual(
                _observe(source, _BLOCKS), (["start", *body, "end"], info, calls)
            )
            for position, call in enumerate(calls, 1):
                with self.subTest(position=position, call=call):
                    self.assertEqual(
                        _observe(source, _BLOCKS, position),
                        ((RuntimeError, call), info, calls[:position]),
                    )

    def test_identical_lines_can_hide_missing_or_reordered_calls(self) -> None:
        """Matching lines alone can hide missing or moved calls."""
        setup = "        blocks_len = len(blocks)\n"
        test = "is_last_block = index + 1 == len(blocks)"
        loop = "for _ in six.moves.range(spacing):\n                lines.append('')"
        cached = _EXTRACTED.replace(test, "is_last_block = index + 1 == blocks_len")
        relocated = _EXTRACTED.replace(setup, "").replace(
            test, setup.strip() + "\n            " + test
        )
        repeated = _EXTRACTED.replace(loop, "lines.extend([''] * spacing)")
        expected = _observe(_ORIGINAL, _BLOCKS)
        for fault, faulty in (
            ("cached length", cached),
            ("setup inside loop", relocated),
            ("list repetition", repeated),
        ):
            with self.subTest(fault=fault):
                actual = _observe(faulty, _BLOCKS)
                self.assertEqual(actual[:2], expected[:2])
                self.assertNotEqual(actual[2], expected[2])


if __name__ == "__main__":
    unittest.main()
