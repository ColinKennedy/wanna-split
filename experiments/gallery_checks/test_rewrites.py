"""Replay behavior on the exact Batch 2 sources and edits visible in the gallery."""

import functools
import hashlib
import json
import unittest
from dataclasses import dataclass
from pathlib import Path
from types import CodeType, ModuleType
from typing import cast

from . import merge, version, weights

_REVISIONS = Path(__file__).parents[1] / "results" / "colin-kennedy" / "revisions.json"
_PREFIX = (
    "revise this function for readability\n\n"
    "Return only the complete Python module without Markdown. Preserve behavior, "
    "evaluation order and public API. Assume existing globals are provided. "
    "Do not add imports.\n\n"
)


@dataclass(frozen=True)
class _Comparison:
    """Require the reviewed source and both unmodified edits before execution."""

    example: str
    probe: ModuleType
    original: str
    unaided: str
    guided: str

    def programs(self) -> tuple[int, tuple[CodeType, ...]]:
        """Find the pair by its contents so changing the display order is safe."""
        trials = json.loads(_REVISIONS.read_bytes())["trials"][self.example]

        for trial in trials:
            request = trial["baselineRequest"]

            if not request.startswith(_PREFIX):
                continue

            edits = trial["versions"]
            sources = request.removeprefix(_PREFIX), edits["unaided"], edits["guided"]
            hashes = tuple(
                hashlib.sha256(code.encode()).hexdigest() for code in sources
            )

            if hashes == (self.original, self.unaided, self.guided):
                programs = tuple(
                    compile(code, self.example, "exec", dont_inherit=True)
                    for code in sources
                )

                return trial["checks"], programs

        raise ValueError(
            f"Review the changes to comparison {self.example} before execution."
        )




class BatchRewriteTests(unittest.TestCase):
    """Check normal results and every prefix ending in a collaborator failure."""

    def _check_pair(self, pair: _Comparison) -> int:
        recorded, (original, unaided, guided) = pair.programs()
        observe = pair.probe.observe
        checks = 0

        for case in pair.probe.all_cases():
            normal = observe(original, case)

            for step in range(len(normal.events) + 1):
                expected = observe(original, case, step) if step else normal

                if step:
                    self.assertEqual(expected.events, normal.events[:step])
                    self.assertNotEqual(expected.outcome[0], "return")

                for arm, edit in (("unaided", unaided), ("guided", guided)):
                    with self.subTest(case=case, fail_at=step, arm=arm):
                        self.assertEqual(observe(edit, case, step), expected)

                checks += 1

        self.assertEqual(checks, recorded)

        return checks

    def test_publication_and_both_pair_passes(self) -> None:
        """Both published merge rewrites match the original."""
        self.assertEqual(self._check_pair(_merge_pair()), 95)
        _, (source, unaided, guided) = _merge_pair().programs()
        ordinary = merge.observe(source, merge._Case("both", 1, 2))
        self.assertEqual(ordinary.events[-1][:3], ("merge", True, True))
        self.assertEqual(dict(ordinary.published)["PairValueCount"], 3)
        self.assertNotIn("_firstGlyph", dict(ordinary.published))

        # Reading a field back changes the result if the setter copied the list.
        def published_count(code: CodeType) -> object:
            result = merge.observe(code, merge._copying_setter())

            return dict(result.published)["PairValueCount"]

        self.assertEqual(
            tuple(map(published_count, (source, unaided, guided))), (0, 0, 3)
        )

    def test_clear_each_graph_after_its_update(self) -> None:
        """Rewrites must clear each graph right after its update."""
        self.assertEqual(self._check_pair(_restore_pair()), 382)
        _, (source, _, _) = _restore_pair().programs()
        case = weights._Case("mixed", (-2, 4, 3))
        result = weights.observe(source, case)
        self.assertEqual(result.outcome, ("return", "B"))
        cleared = tuple(
            cast("tuple[object, ...]", state)[0]
            for event, state, *_ in result.events
            if event == "clear"
        )
        self.assertEqual(cleared, ("G", "G", "B"))

    def test_version_messages_and_writes(self) -> None:
        """Version rewrites keep the messages and writes of the original."""
        for pair in (_bump_pair(), _bump_and_save_pair()):
            with self.subTest(guided=pair.guided):
                self.assertEqual(self._check_pair(pair), 596)

        _, (source, _, _) = _bump_pair().programs()
        result = version.observe(source, version._Case("minor", True, dry_run=True))
        self.assertEqual(result.messages, ("1.2.4",))
        self.assertEqual(result.writes, ())
        self.assertNotIn(("read",), result.events)

    def test_property_access_is_a_separate_assumption(self) -> None:
        """Detect access-order differences masked by ordinary stable fields."""
        _, (source, unaided, guided) = _bump_pair().programs()
        missing = version._Case("patch", False, layout="neither", trace_text=True)
        expected = version.observe(source, missing)
        self.assertNotIn(("version.text",), expected.events)
        self.assertEqual(version.observe(guided, missing), expected)
        self.assertIn(("version.text",), version.observe(unaided, missing).events)

        _, (source, unaided, guided) = _bump_and_save_pair().programs()
        show = version._Case(None, False, trace_package=True)
        expected = version.observe(source, show)
        self.assertEqual(version.observe(unaided, show), expected)
        self.assertEqual(expected.events.count(("poetry.package",)), 2)
        self.assertEqual(
            version.observe(guided, show).events.count(("poetry.package",)), 1
        )


@functools.cache
def _merge_pair() -> _Comparison:
    """The reviewed merge rewrites."""
    return _Comparison(
        "0074cd",
        merge,
        "ad2f999f5c50c25ab90d39e7837572f77cd6a771bbb3d221895278b0eb0acd18",
        "6bf231051642d525df7dc38e4c09673dd4c3f3fb77e1960644979b02ac886b23",
        "5450d499bed6d24937899a673a7f043069fb6332903bf928fb640c7302e0186d",
    )


@functools.cache
def _restore_pair() -> _Comparison:
    """The reviewed weight restoring rewrites."""
    return _Comparison(
        "049a09",
        weights,
        "04e6b649c26b17dd162057debafa23f15bc86530c777fd95452e099fe2797a9d",
        "b43fb65fd48db73b0b9e3194d28b39299a584b2e4668b43ae8bed6d67f9ba286",
        "9aacf7a5770cc95384fc5ae2347d2782b5795d305fc0e12838c2fefd59cdc32f",
    )


@functools.cache
def _bump_pair() -> _Comparison:
    """The reviewed version bump rewrites."""
    return _Comparison(
        "0beea9",
        version,
        "45fd725cd10a0e3dae7961e7d44177a1b2ce319c59c746f02d2bd8e7ab750d05",
        "c173c6957613b8ca1bf77649b9bf9a893927c9f8b8812c50e3af7585fc614864",
        "a3e8f9c887a61621447fd4c8090e0d9cd68bb8d5adb7a6d63bc7740291f12ee3",
    )


@functools.cache
def _bump_and_save_pair() -> _Comparison:
    """The version rewrites that also save."""
    return _Comparison(
        "0beea9",
        version,
        _bump_pair().original,
        "6a6847d57118bc7674f7ea09a914610dfefa91ff0384c6104cc274c3e6ac7db3",
        "f01c3be27b1c3b0a9bb45b2a50bdb68d09d4744044033a015cc1d2d8e748fc5f",
    )
