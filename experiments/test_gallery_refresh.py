"""Refresh a temporary gallery without running any of its Python snippets."""

import ast
import collections
import contextlib
import io
import json
import pathlib
import runpy
import subprocess
import tempfile
import types
import unittest
from collections.abc import Callable, Sequence
from typing import NotRequired, TypedDict, cast
from unittest import mock

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from . import cli_report
else:
    import cli_report

_FOLDER = pathlib.Path(__file__).parent / "results" / "colin-kennedy"
_GALLERY_TOOLS = runpy.run_path(str(_FOLDER / "refresh.py"))
_REFRESH = _GALLERY_TOOLS["main"]
_MODULE = _GALLERY_TOOLS["_module"]
_SCRIPT = _GALLERY_TOOLS["_script"]
_RECORDS = '<script id="records" type="application/json">'
_CURRENT = '<script id="current" type="application/json">'
_END = "</script>"
# The reviewed answers that the planner does not give, with what it says instead.
_DIFFERENCES = types.MappingProxyType(
    {
        uid: tuple(map(tuple, row["found"]))
        for uid, row in json.loads(
            (_FOLDER / "differences.json").read_text(encoding="utf-8")
        ).items()
    }
)


class _Reader(TypedDict):
    id: str
    start: int
    end: int
    verdict: str


class _Proposal(TypedDict):
    id: str
    verdict: str


class _Region(TypedDict):
    name: str
    start: int
    end: int


class _Entry(TypedDict, total=False):
    id: str
    name: str
    project: str
    path: str
    lo: int
    hi: int
    size: int
    url: str
    readers: list[_Reader]
    plan: list[cli_report.OperationReport]
    proposal: _Proposal
    previous: list[cli_report.OperationReport]
    previousProposal: _Proposal
    cohort: str
    category: str
    match: str
    recent: bool
    history: list[bool]
    target: str
    targets: list[_Region]
    pair: str
    sha: str


class _Project(TypedDict, total=False):
    sha: str
    files: int
    functions: int
    before: int
    flagged: int


class _View(TypedDict):
    guidance: object
    judges: list[dict[str, bool]]
    versions: dict[str, dict[str, object]]
    exploratory: NotRequired[bool]
    againstOriginal: NotRequired[object]


class _Followups(TypedDict):
    reviews: object
    trials: dict[str, list[_View]]


class _Reviewed(TypedDict):
    trials: dict[str, list[dict[str, dict[str, str]]]]


class _Dataset(TypedDict, total=False):
    items: dict[str, _Entry]
    order: list[str]
    tour: list[str]
    licenses: dict[str, str]
    projects: dict[str, _Project]
    calibration: list[_Entry]


class GalleryRefreshTests(unittest.TestCase):
    """Refreshing the published gallery."""
    def setUp(self) -> None:
        """Make a temporary gallery file."""
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.gallery = pathlib.Path(folder) / "index.html"
        self.errors = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def _check_ranges(
        self,
        uid: str,
        plans: list[list[cli_report.OperationReport]],
        reviewed: tuple[tuple[int, int], ...],
    ) -> None:
        """Expect the reviewed lines, or the recorded ones if they differ."""
        self.assertNotEqual(_DIFFERENCES.get(uid), reviewed, "No longer a difference")
        self.assertEqual(_ranges(plans), _DIFFERENCES.get(uid, reviewed))

    def _check_panels(self, read: "Callable[[str], _Dataset]") -> None:
        """Check the records and reader ranges of every panel."""
        known = set(read("records")["items"])

        for panel, count in (
            ("fresh", 48),
            ("changes", 10),
            ("second", 66),
            ("third", 234),
        ):
            dataset = read(panel)
            items = dataset["items"]
            self.assertEqual(len(items), count)
            self.assertCountEqual(dataset["order"], items)
            self.assertTrue(set(dataset["tour"]) <= items.keys())
            self.assertTrue(known.isdisjoint(items))
            known.update(items)
            self.assertEqual(items.keys(), read(panel + "-current").keys())

            for uid, item in items.items():
                with self.subTest(panel=panel, uid=uid):
                    project = item["project"]
                    self.assertTrue(dataset["licenses"][project])
                    commit = dataset["projects"][project]["sha"]
                    self.assertEqual(
                        item["url"],
                        f"https://github.com/{project}/blob/{commit}/{item['path']}#L{item['lo']}-L{item['hi']}",
                    )
                    tree = ast.parse(_MODULE(item))
                    suites = tuple(
                        value
                        for node in ast.walk(tree)
                        for _, value in ast.iter_fields(node)
                        if isinstance(value, list)
                        and value
                        and isinstance(value[0], ast.stmt)
                    )
                    self.assertEqual(len(item["readers"]), 2)
                    self.assertEqual(bool(item["plan"]), bool(item["proposal"]))

                    if item.get("previousProposal"):
                        self.assertTrue(item["previous"])

                        if panel != "third":
                            self.assertFalse(item["proposal"])

                        self.assertEqual(item["previousProposal"]["id"], uid)

                    if item["proposal"]:
                        self.assertEqual(item["proposal"]["id"], uid)

                    for reader in item["readers"]:
                        self.assertEqual(reader["id"], uid)
                        first, last = reader["start"], reader["end"]

                        if reader["verdict"] != "split":
                            self.assertEqual((first, last), (0, 0))

                            continue

                        self.assertLessEqual(first, last)
                        self.assertTrue(
                            any(
                                any(s.lineno == first for s in suite)
                                and any(s.end_lineno == last for s in suite)
                                for suite in suites
                            ),
                            (first, last),
                        )

    def _check_samples(self, read: "Callable[[str], _Dataset]") -> "_Dataset":
        """Check the sampled projects and verdicts."""
        fresh = read("fresh")
        self.assertEqual(len(fresh["projects"]), 6)
        second = read("second")
        self.assertEqual(len(second["projects"]), 8)
        self.assertTrue(
            second["projects"].keys().isdisjoint(read("changes")["projects"])
        )
        self.assertEqual(
            tuple(
                sum(p[k] for p in second["projects"].values())
                for k in ("functions", "flagged")
            ),
            (4400, 687),
        )
        self._check_sample(
            fresh,
            {
                "clearQuiet": 17,
                "splitQuiet": 11,
                "splitFlag": 3,
                "other": 4,
                "mixed": 1,
            },
        )
        self._check_sample(
            second,
            {
                "clearQuiet": 13,
                "splitQuiet": 21,
                "splitFlag": 4,
                "other": 7,
                "mixed": 3,
            },
        )

        for reviewed_panel, votes in (
            (fresh, {"use": 7, "revise": 3, "skip": 6}),
            (second, {"use": 10, "revise": 5, "skip": 6}),
        ):
            self.assertEqual(
                collections.Counter(
                    r["proposal"]["verdict"]
                    for r in reviewed_panel["items"].values()
                    if r["plan"]
                ),
                votes,
            )

        self.assertEqual(
            {k for k, row in second["items"].items() if row["cohort"] == "difference"},
            {"3a9e53", "509382"},
        )
        self.assertEqual(
            second["items"]["3a9e53"]["previousProposal"]["verdict"], "skip"
        )
        self.assertEqual(second["items"]["509382"]["previous"], [])

        return second

    def test_new_panels_preserve_the_first_run_and_the_blind_review(self) -> None:
        """Independently check membership, votes, links and complete statement spans."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")

        def read(name: str) -> _Dataset:
            start, end = _SCRIPT(page, name)
            dataset: _Dataset = json.loads(page[start:end])

            return dataset

        self._check_panels(read)

        second = self._check_samples(read)
        self.assertEqual(second["items"]["509382"]["proposal"]["verdict"], "use")
        changes = read("changes")
        self.assertEqual(
            tuple(
                sum(p[k] for p in changes["projects"].values())
                for k in ("files", "functions", "before", "flagged")
            ),
            (2062, 31380, 1587, 1592),
        )
        self.assertCountEqual(
            changes["tour"], ("c4dffc", "43e907", "05285f", "733a62", "e62db4")
        )

        for uid, item in changes["items"].items():
            self.assertEqual(item["previous"] != item["plan"], uid in changes["tour"])
            self.assertEqual(changes["items"][item["match"]]["match"], uid)

    def test_third_batch_preserves_the_blind_sample_and_the_comparison(self) -> None:
        """Extra recommendations and prior decisions never enter the score."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")

        def read(name: str) -> _Dataset:
            start, end = _SCRIPT(page, name)
            dataset: _Dataset = json.loads(page[start:end])

            return dataset

        third = read("third")
        rows = tuple(third["items"].values())
        self.assertEqual(len(third["projects"]), 16)

        for previous in ("records", "fresh", "changes", "second"):
            self.assertTrue(
                third["projects"].keys().isdisjoint(read(previous)["projects"])
            )

        self.assertEqual(sum(p["functions"] for p in third["projects"].values()), 3910)
        self.assertEqual(
            collections.Counter(row["cohort"] for row in rows),
            {"primary": 96, "extra": 32, "difference": 106},
        )
        self._check_sample(
            third,
            {
                "splitFlag": 10,
                "splitQuiet": 29,
                "clearQuiet": 38,
                "clearFlag": 4,
                "other": 7,
                "mixed": 8,
            },
            expected_flags=16,
        )
        self.assertEqual(sum("previous" in row for row in rows), 111)
        self.assertEqual(sum(row["recent"] for row in rows), 4)

        for row in rows:
            self.assertEqual(row["history"][-1], bool(row["plan"]))
            self.assertEqual(row["history"][0], bool(row.get("previous", row["plan"])))
            self.assertEqual(
                bool(row.get("previous")), bool(row.get("previousProposal"))
            )

        self.assertEqual(
            collections.Counter(
                (row["history"][0], row["history"][-1])
                for row in rows
                if row["history"][0] != row["history"][-1]
            ),
            {(True, False): 63, (False, True): 17},
        )
        controls = third["calibration"]
        self.assertEqual(len({x["id"] for x in controls}), 24)
        decisions = cast("dict[str, dict[str, str]]", read("batch-actions"))

        for item in controls:
            self.assertNotIn(item["id"], third["items"])
            action = decisions[item["id"]]["action"]
            self.assertEqual(item["target"], "leave" if action == "leave" else "split")

    def test_rematch_pairs_keep_the_original_callers_and_helper_ranges(self) -> None:
        """Every comparison uses two intact modules and one selected caller."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        start, end = _SCRIPT(page, "rematch")
        data = json.loads(page[start:end])
        items = data["items"]
        inlined = tuple(i for i in items.values() if i["cohort"] == "inlined")
        self.assertEqual((len(items), len(inlined)), (38, 19))
        self.assertCountEqual(data["order"], items)
        self.assertCountEqual(data["tour"], (r["id"] for r in inlined if not r["plan"]))
        self.assertEqual(len(data["tour"]), 11)
        self.assertEqual(sum(len(item["targets"]) for item in inlined), 53)

        for item in inlined:
            with self.subTest(case=item["id"]):
                original = items[item["pair"]]
                self.assertEqual(original["pair"], item["id"])
                self.assertEqual(original["cohort"], "reference")
                self.assertEqual(original["name"], item["name"])
                self.assertFalse(original["targets"])
                self.assertNotEqual(original["sha"], item["sha"])
                names = frozenset(
                    n.name
                    for n in ast.walk(ast.parse(_MODULE(original)))
                    if isinstance(n, ast.FunctionDef)
                )
                tree = ast.parse(_MODULE(item))
                suites = tuple(
                    body
                    for node in ast.walk(tree)
                    for _, body in ast.iter_fields(node)
                    if isinstance(body, list) and body and isinstance(body[0], ast.stmt)
                )
                previous = item["lo"]

                for region in item["targets"]:
                    self.assertIn(region["name"], names)
                    first, last = region["start"], region["end"]
                    self.assertTrue(previous < first <= last <= item["hi"])
                    self.assertTrue(
                        any(
                            any(s.lineno == first for s in suite)
                            and any(s.end_lineno == last for s in suite)
                            for suite in suites
                        ),
                        region,
                    )
                    previous = last

        with self.assertRaisesRegex(ValueError, "Source changed"):
            _MODULE(dict(inlined[0], sha="changed"))

    def test_conditional_module_definition_retains_its_name_and_offset(self) -> None:
        """A definition under a condition keeps its name and offset."""
        item = {
            "name": "render",
            "lo": 7,
            "hi": 8,
            "source": {"lines": ("    def render():", "        return 1")},
        }
        definition = ast.parse(_MODULE(item)).body[0].body[0]
        self.assertEqual((definition.name, definition.lineno), ("render", 7))

        with self.assertRaises(ValueError):
            _MODULE(dict(item, lo=1, hi=2))

    def _check_sample(
        self, fresh: "_Dataset", categories: dict[str, int], expected_flags: int = 4
    ) -> None:
        """Keep eligibility and agreement independent of the extra recommendations."""
        rows = tuple(fresh["items"].values())
        primary = tuple(r for r in rows if r["cohort"] == "primary")

        for project in fresh["projects"]:
            for low, high in ((12, 19), (20, 34), (35, 60)):
                self.assertEqual(
                    sum(
                        r["project"] == project and low <= r["size"] <= high
                        for r in primary
                    ),
                    2,
                )

            self.assertEqual(
                sum(
                    r["project"] == project
                    and r["cohort"] == "extra"
                    and bool(r["plan"])
                    for r in rows
                ),
                2,
            )

        self.assertEqual(
            collections.Counter(r["category"] for r in primary), categories
        )
        self.assertEqual(sum(bool(r["plan"]) for r in primary), expected_flags)

    def test_new_panels_show_real_plans_for_every_example(self) -> None:
        """Run the CLI on each snippet without consulting the reviewers' ideas."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        expected = {
            "406653": ((118, 124), (127, 135)),
            "099a1a": ((79, 114),),
            "113a2f": ((393, 403), (409, 441)),
            "002d1f": ((1452, 1466),),
            "0090f1": ((370, 395), (398, 403)),
            "01936a": ((1144, 1162),),
            "056702": ((134, 154),),
            "056d78": ((1532, 1538), (1577, 1581)),
            "091177": ((729, 751), (756, 761), (766, 791)),
            "0c4ec2": ((1375, 1391),),
            "12a9ff": ((946, 957), (961, 976)),
            "18c310": ((313, 330),),
            "509382": ((729, 741), (744, 746)),
            "3a9e53": (),
            "08340b": (),
            "0c4f49": (),
            # Pin actual first plans separately from the manually mapped
            # helpers. A flag anywhere else in the caller is insufficient.
            "absolute": ((22, 33),),
            "bumpresults": ((25, 30), (49, 54), (60, 65)),
            "bumpversion": ((24, 36), (41, 49)),
            "docs": ((23, 36), (37, 48)),
            "duplicates": ((14, 15), (18, 22)),
            "levels": ((24, 49),),
            "moveimports": ((30, 38), (47, 58)),
            "moverequirements": ((18, 42), (46, 55), (57, 66), (77, 91)),
            "packagehelp": ((34, 50), (60, 64), (67, 84)),
            "parser": ((17, 32), (34, 104), (105, 115)),
            "pipinstall": ((44, 73),),
            "plugins": ((20, 27),),
            "report": ((15, 24), (52, 58), (60, 67), (69, 81), (83, 90)),
            "repository": ((36, 50),),
            "shared": ((30, 46),),
            "sphinxconf": ((54, 63),),
            "symlinks": ((11, 14), (19, 27)),
            "testenv": ((26, 41),),
            "unpack": ((10, 20), (22, 29), (31, 39), (41, 46)),
        }
        quiet = frozenset(
            [
                "001d76",
                "1a29ee",
                "0ca5e3",
                "008906",
                "009c55",
                "00d466",
                "013a17",
                "025574",
                "02dabc",
                "035295",
                "03bb3e",
                "04343b",
                "04bac2",
                "062c0c",
                "07857c",
                "0ac6cf",
                "0b86ad",
                "0b8d35",
                "0ef35a",
                "2284f1",
                "absolute-original",
                "bumpversion-original",
                "docs-original",
                "duplicates-original",
                "levels-original",
                "moveimports-original",
                "report-original",
                "repository-original",
                "shared-original",
                "sphinxconf-original",
                "symlinks-original",
                "testenv-original",
                "unpack-original",
            ]
        )
        expected.update(dict.fromkeys(quiet, ()))

        for panel in ("fresh", "changes", "second", "third", "rematch"):
            start, end = _SCRIPT(page, panel)
            items = json.loads(page[start:end])["items"]
            start, end = _SCRIPT(page, panel + "-current")
            current = json.loads(page[start:end])
            paths = tuple(self.gallery.with_name(f"{uid}.py") for uid in items)

            for path in paths:
                path.write_text(_MODULE(items[path.stem]), encoding="utf-8")

            for path, report in zip(paths, _lint(*paths), strict=True):
                uid = path.stem

                with self.subTest(panel=panel, uid=uid):
                    self.assertEqual(pathlib.Path(report["file"]), path)
                    plans: list[list[cli_report.OperationReport]] = next(
                        (
                            f["plans"]
                            for f in report["findings"]
                            if f["function"] == items[uid]["name"]
                        ),
                        [],
                    )
                    self.assertEqual(plans, current[uid])

                    if uid in expected:
                        self._check_ranges(uid, plans, expected.pop(uid))

        self.assertFalse(expected)

    def test_batch_two_matches_the_reviewed_decisions(self) -> None:
        """Pin the first plan independently of the viewer's suggested caller text."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        start, end = _SCRIPT(page, "second")
        originals = json.loads(page[start:end])["items"]
        start, end = _SCRIPT(page, "second-current")
        current = json.loads(page[start:end])
        start, end = _SCRIPT(page, "batch-actions")
        review = json.loads(page[start:end])
        unchanged = frozenset(
            (
                "000bbd",
                "000d1b",
                "000ff4",
                "00250a",
                "002a5e",
                "004a17",
                "00b063",
                "00f8c7",
                "018b2e",
                "01afb9",
                "01d8f7",
                "02a2b3",
                "039486",
                "06183f",
                "0d847a",
                "0e4635",
                "101ea8",
                "1c63dd",
                "1c87fe",
                "1cc20b",
                "2744b0",
                "3a9e53",
                "3aed3c",
            )
        )
        revised = {
            "001c7d": ((271, 281),),
            "003784": ((32, 40),),
            "0039fc": ((142, 150),),
            "005f5a": ((610, 621),),
            "0074cd": ((381, 390), (393, 419)),
            "007bce": ((1172, 1191),),
            "00b0e1": ((2932, 2942),),
            "018693": ((276, 294),),
            "030a09": ((398, 406),),
            "039cb6": ((134, 175),),
            "049a09": ((667, 678), (687, 689), (691, 693)),
            "05aa54": ((188, 214),),
            "0668a1": ((3545, 3562),),
            "086e1e": ((2773, 2807), (2809, 2819)),
            "0ac3c0": ((521, 529),),
            "0beea9": ((56, 77),),
            "0d0e46": ((548, 581),),
            "11f63b": (),
            "120a22": ((3415, 3435),),
            "18ac49": ((141, 176), (178, 196), (199, 210)),
            "1f12fe": ((1971, 1993),),
            "29cab6": ((528, 554),),
            "355074": ((203, 219), (221, 248)),
            "36cb4e": ((176, 199),),
            "455f0e": ((310, 317), (327, 334)),
        }
        self.assertEqual(review.keys(), originals.keys())
        self.assertEqual(current.keys(), originals.keys())
        self.assertEqual(
            collections.Counter(r["action"] for r in review.values()),
            {"missed": 15, "close": 7, "leave": 23, "change": 3, "keep": 18},
        )
        self.assertEqual(
            {uid for uid, r in review.items() if r["action"] == "leave"}, unchanged
        )
        self.assertEqual(
            {
                uid
                for uid, r in review.items()
                if r["action"] in ("missed", "close", "change")
            },
            revised.keys(),
        )
        # The old reviews pin the complete interfaces. Pin the new rule IDs
        # separately so a new field cannot disguise a resolved disagreement.
        reviewed_rules = {
            "0181d9": ("WS202",) * 4,
            "509382": ("WS213", "WS201"),
            "22cd12": ("WS204",),
            "23c6a9": ("WS208",),
        }

        for uid, item in originals.items():
            with self.subTest(uid=uid):
                plans = current[uid]

                if uid in _DIFFERENCES:
                    self.assertEqual(_ranges(plans), _DIFFERENCES[uid])
                    # Remove the difference once the planner agrees.
                    self.assertNotEqual(_reviewed_interface(plans[0]), item["plan"])
                elif uid in unchanged:
                    self.assertFalse(item["plan"])
                    self.assertFalse(plans)
                elif uid in revised:
                    first = plans[0] if plans else []
                    self.assertEqual(
                        tuple((op["start"], op["end"]) for op in first), revised[uid]
                    )

                    if revised[uid]:
                        self.assertEqual(
                            tuple(
                                (op["start"], op["end"]) for op in review[uid]["ops"]
                            ),
                            revised[uid],
                        )
                else:
                    self.assertTrue(item["plan"])
                    self.assertEqual(_reviewed_interface(plans[0]), item["plan"])
                    self.assertEqual(
                        tuple(op["code"] for op in plans[0]),
                        reviewed_rules.get(uid, ("WS201",)),
                    )

    def test_batch_two_interfaces_preserve_effects_and_control_flow(self) -> None:
        """Keep nested helpers, paired writes and early exits visible to an editor."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        start, end = _SCRIPT(page, "second-current")
        plans = json.loads(page[start:end])
        init, fill = plans["0074cd"][0]
        self.assertEqual(init["appends_to"], "pvrs")
        self.assertEqual(fill["mutates"], ["padded"])
        self.assertEqual(fill["inputs"], ["glyphs", "merger", "padded", "self"])
        (bump,) = plans["0beea9"][0]
        (save,) = bump["children"]
        self.assertEqual(bump["inputs"], ["self", "version"])
        self.assertEqual(save["inputs"], bump["inputs"])
        self.assertEqual((save["start"], save["end"]), (69, 77))
        project, packaging, build = plans["18ac49"][0]
        self.assertEqual(project["mutates"], ["content"])
        self.assertEqual(packaging["mutates"], ["content"])
        self.assertEqual(build["outputs"], ["build_system"])
        (author,) = project["children"]
        self.assertEqual(author["caller_append"], 'project_content["authors"]')
        self.assertEqual((author["start"], author["end"]), (145, 153))
        parameters, first, second = plans["049a09"][0]
        self.assertNotIn("reuse", parameters)
        self.assertEqual(first["reuse"], second["reuse"])
        self.assertEqual(first["inputs"][1:], second["inputs"][1:])
        self.assertEqual((first["mutates"], second["mutates"]), (["G"], ["B"]))
        self.assertEqual(plans["05aa54"][0][0]["success_flag"], "ok")
        self.assertEqual(
            plans["0ac3c0"][0][0]["mutates"], ["known_hash", "required_hash"]
        )
        self.assertEqual(
            plans["0039fc"][0][0]["assignment"],
            {"target": "self.area", "value": "area / 2"},
        )
        self.assertTrue(plans["36cb4e"][0][0]["fallback_none"])

        for uid in ("001c7d", "29cab6", "007bce"):
            self.assertTrue(plans[uid][0][0]["returns_branch"])

    def test_real_planner_on_the_reviewed_functions(self) -> None:
        """Check every displayed plan and independently pin the reviewed boundaries."""
        html = (_FOLDER / "index.html").read_text(encoding="utf-8")
        items = json.loads(html.split(_RECORDS)[1].split(_END)[0])["items"]
        current = json.loads(html.split(_CURRENT)[1].split(_END)[0])
        self.assertEqual(items.keys(), current.keys())
        expected = {
            "8728ed": ((141, 146), (156, 169)),  # GoogleStyle.draw
            "8df51c": ((586, 601), (605, 625)),  # _canonicalize
            "a81240": ((785, 793), (801, 812), (814, 820), (822, 841), (843, 859)),
            "ce577d": ((1643, 1670),),  # menu_path
            "fe2413": ((303, 332),),  # Directive.run
            "692aea": ((347, 368),),  # add_action
            "d56976": ((204, 210), (212, 217), (218, 225)),  # _simple_candidate
            "a0b392": ((132, 137),),  # MayaBehaviorControl.assign
            "d23de9": ((73, 81),),  # _get_defined_identifiers
            "9f5a91": ((100, 106), (112, 118)),  # get_block_order
            "06b0fb": ((45, 54),),  # _help_map_lines
            "110771": (),  # _numbers
            "028444": (),  # _build_palette
            "a48786": (),  # _input_summary
            "0a2b0a": ((900, 924),),  # _get_table_data
            "ea742b": ((415, 435),),  # get_environment
            "0acac3": ((445, 449),),  # get_script
            "bbdfa5": ((53, 75),),  # _run_houdini_setup
            "349b1f": ((424, 432), (434, 442)),  # update_appearance
            "3e3af2": ((69, 86),),  # _get_buffer_context
            "156886": ((159, 172),),  # write_agentic_html
            "382772": ((1073, 1079),),  # _generate_readme_text
            "a96ff5": (),  # _get_all_intersphinx_roots
            "00e9a9": (),  # slots_of
            "74a74a": (),  # _pins_from
            "e4c5e1": ((235, 241),),  # _authorized, including the default
            "bf3872": ((262, 268),),  # LayoutNotes.to_dict
        }
        paths = tuple(self.gallery.with_name(f"{uid}.py") for uid in items)

        for path in paths:
            path.write_text(_MODULE(items[path.stem]), encoding="utf-8")

        for path, report in zip(paths, _lint(*paths), strict=True):
            uid = path.stem
            name = items[uid]["name"]

            with self.subTest(uid=uid, name=name):
                self.assertEqual(pathlib.Path(report["file"]), path)
                plans: list[list[cli_report.OperationReport]] = next(
                    (f["plans"] for f in report["findings"] if f["function"] == name),
                    [],
                )
                self.assertEqual(plans, current[uid])

                if uid not in expected:
                    continue

                first = plans[0] if plans else []
                self._check_ranges(uid, plans, expected[uid])

                if uid == "8df51c":
                    validate, resolve = first
                    self.assertEqual(validate["inputs"], ["alias", "written"])
                    self.assertEqual(validate["outputs"], ["problem"])
                    self.assertEqual(resolve["inputs"], ["layout"])
                    self.assertEqual(resolve["outputs"], [])
                    self.assertEqual(resolve["hidden"], ["aliases", "resolve", "step"])
                    self.assertEqual(
                        resolve["owned_closure"],
                        {"name": "resolve", "captures": ["aliases", "layout"]},
                    )

                if uid == "3e3af2":
                    (convert,) = first
                    self.assertEqual(convert["inputs"], ["boundary"])
                    self.assertEqual(convert["outputs"], [])
                    self.assertEqual(convert["converts"], "boundary")
                    self.assertEqual(convert["hidden"], ["boundary_was_not_found"])

                if uid == "156886":
                    (payload,) = first
                    self.assertEqual(payload["inputs"], ["plan", "rows"])
                    self.assertEqual(payload["outputs"], ["payload"])
                    self.assertEqual(payload["hidden"], ["tags"])

                if uid == "382772":
                    (section,) = first
                    self.assertEqual(section["inputs"], ["plugins", "root", "sort"])
                    self.assertEqual(section["outputs"], ["middle"])
                    self.assertEqual(section["hidden"], ["table_data", "tables"])

                if uid == "a81240":
                    self.assertEqual(
                        [op.get("appends_to") for op in first],
                        [None, "lines", "lines", "lines", "lines"],
                    )
                    self.assertEqual(first[3]["outputs"], ["tab_refs"])
                    self.assertEqual(first[4]["outputs"], ["buddies"])

                if uid == "fe2413":
                    (build,) = first
                    self.assertEqual(
                        build["inputs"],
                        ["is_link_requested", "is_source_requested", "result", "self"],
                    )
                    self.assertEqual(build["hidden"], ["node", "results"])
                    self.assertEqual(build["returns"], "results")
                    self.assertEqual(build["outputs"], [])

                if uid == "692aea":
                    (resolve,) = first
                    self.assertEqual(resolve["inputs"], ["action", "context"])
                    self.assertEqual(resolve["outputs"], ["hierarchy"])
                    self.assertEqual(resolve["resolved_from"], "context")
                    self.assertEqual(resolve["hidden"], [])

                if uid == "d56976":
                    self.assertEqual(
                        [op["hidden"] for op in first],
                        [["name"], ["accessible"], ["text"]],
                    )

                    for arm in first:
                        self.assertEqual(arm["inputs"], ["base", "widget"])
                        self.assertEqual(arm["outputs"], [])
                        self.assertEqual(arm["fills"], "base")

                if uid == "a0b392":
                    (write,) = first
                    self.assertEqual(
                        write["inputs"], ["cls", "from_object", "settings"]
                    )
                    self.assertEqual(write["outputs"], [])
                    self.assertEqual(write["hidden"], ["attr", "is_locked"])
                    self.assertFalse(write["checks"])
                    self.assertNotIn("returns", write)

                if uid == "0a2b0a":
                    (download,) = first
                    self.assertEqual(download["inputs"], ["plugins", "root", "unknown"])
                    self.assertEqual(download["outputs"], ["repositories"])
                    self.assertEqual(download["appends_to"], "unknown")

                if uid == "ea742b":
                    (environment,) = first
                    self.assertEqual(
                        environment["inputs"], ["vim_force_python_version"]
                    )
                    self.assertEqual(environment["outputs"], ["environment"])
                    self.assertEqual(
                        environment["hidden"], ["exc", "force_python_version"]
                    )

                if uid == "0acac3":
                    (configure,) = first
                    self.assertEqual(configure["inputs"], [])
                    self.assertEqual(configure["outputs"], [])

                if uid == "bbdfa5":
                    (fields,) = first
                    self.assertEqual(fields["inputs"], ["self"])
                    self.assertEqual(fields["outputs"], [])
                    self.assertEqual(fields["hidden"], ["major", "minor", "patch"])

                if uid == "349b1f":
                    lookup, populate = first
                    self.assertEqual(lookup["inputs"], ["self"])
                    self.assertEqual(lookup["outputs"], ["reference_object"])
                    self.assertEqual(populate["inputs"], ["reference_object", "self"])
                    self.assertEqual(populate["outputs"], [])
                    self.assertEqual(
                        populate["hidden"], ["assigned_direction_object", "info", "key"]
                    )

                if uid == "d23de9":
                    (collect,) = first
                    self.assertEqual(collect["inputs"], ["node"])
                    self.assertEqual(collect["outputs"], [])
                    self.assertEqual(collect["returns"], "names")
                    self.assertEqual(collect["hidden"], ["node_"])

                if uid == "9f5a91":
                    plain, styled = first
                    self.assertEqual([op["reuse"] for op in first], [100, 100])
                    self.assertEqual(plain["inputs"], ["order_info"])
                    self.assertEqual(styled["inputs"], ["blocks"])
                    self.assertEqual(plain["returns"], "tuple(blocks)")
                    self.assertEqual(styled["returns"], "tuple(output_blocks)")
                    self.assertEqual(plain["hidden"], ["block"])
                    self.assertEqual(styled["hidden"], ["block", "output_blocks"])

                if uid == "ce577d":
                    (walk,) = first
                    self.assertEqual(
                        walk["inputs"], ["menus", "ref", "registry", "segments"]
                    )
                    self.assertEqual(walk["outputs"], ["current", "found", "walked"])
                    self.assertEqual(
                        walk["hidden"],
                        [
                            "candidates",
                            "index",
                            "labels",
                            "match",
                            "segment",
                            "shown",
                            "sub",
                            "wanted",
                        ],
                    )

    def _lint_guided(self, reviewed: "_Reviewed") -> cli_report.FileReport:
        """Write the guided rewrite and lint it."""
        (trial,) = reviewed["trials"]["ce577d"]
        path = self.gallery.with_name("walk.py")
        path.write_text(trial["versions"]["guided"], encoding="utf-8")
        (report,) = _lint(path)

        return report

    def _lint_reviewed_walk(self) -> cli_report.FileReport:
        """Lint the reviewed menu walk."""
        reviewed = json.loads((_FOLDER / "revisions.json").read_bytes())
        report = self._lint_guided(reviewed)

        return report

    def test_menu_walk_needs_no_further_split_after_extraction(self) -> None:
        """A second run should leave the new caller and its helper alone."""
        report = self._lint_reviewed_walk()
        self.assertEqual(report["findings"], [])

    def _read_followups(self) -> "_Followups":
        """Read the follow-up trials that the page embeds."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        marker = '<script id="followups" type="application/json">'
        followups: _Followups = json.loads(page.split(marker)[1].split(_END)[0])

        return followups

    def test_gallery_displays_the_reviewed_edits_and_keeps_failed_trials_separate(
        self,
    ) -> None:
        """Never count an observed behavior change as a readability win."""
        followups = self._read_followups()
        saved = json.loads((_FOLDER / "revisions.json").read_bytes())
        self.assertEqual(followups["reviews"], saved["reviews"])

        for uid, trials in saved["trials"].items():
            views = followups["trials"][uid]

            for trial, view in zip(trials, views, strict=True):
                self.assertEqual(view["guidance"], trial["guidance"])
                self.assertEqual(view["judges"], trial["judges"])
                self.assertEqual(
                    sorted(vote["guidedFirst"] for vote in view["judges"]),
                    [False, True],
                )
                self.assertTrue(
                    trial["baselineRequest"].startswith(
                        "revise this function for readability\n"
                    )
                )

                for side in ("guided", "unaided"):
                    code = trial["versions"][side]
                    self.assertEqual(view["versions"][side]["lines"], code.splitlines())
                    compile(code, uid, "exec")

                if "failures" in trial:
                    mismatches = any(
                        events
                        for failure in trial["failures"].values()
                        for events in failure.values()
                    )
                    self.assertEqual(view.get("exploratory", False), mismatches)
                else:
                    self.assertEqual(view["againstOriginal"], trial["againstOriginal"])

    def test_every_frozen_source_keeps_its_original_lines_across_batches(self) -> None:
        """Check the files supplied to wanna-split against the embedded source records."""
        html = (_FOLDER / "index.html").read_text(encoding="utf-8")
        records = html.split(_RECORDS)[1].split(_END)[0]
        items = json.loads(records)["items"]
        self.assertEqual(len(items), 160)
        remaining = iter(items.values())
        self.gallery.write_text(
            f"{_RECORDS}{records}{_END}{_CURRENT}{{}}{_END}", encoding="utf-8"
        )

        def inspect(command: tuple[object, ...], *, cwd: str) -> str:
            binary, *options = command[:4]
            self.assertEqual(binary, pathlib.Path("my-linter").resolve())
            self.assertEqual(options, ["--json", "--maximum-plans", "3"])

            for name in cast("tuple[str, ...]", command[4:]):
                item = next(remaining)
                text = (pathlib.Path(cwd) / name).read_text(encoding="utf-8")
                lines = text.splitlines()
                self.assertEqual(lines[item["lo"] - 1 :], item["source"]["lines"])
                owners = item["name"].split(".")[:-1]
                self.assertEqual(
                    [line.strip() for line in lines[: item["lo"] - 1] if line],
                    [f"class {owner}:" for owner in owners],
                )

            return json.dumps([{"file": name, "findings": []} for name in command[4:]])

        with mock.patch.object(subprocess, "check_output", side_effect=inspect) as run:
            self.assertEqual(_REFRESH(["--binary", "my-linter"], self.gallery), 0)
            self.assertGreater(run.call_count, 1)

        self.assertIsNone(next(remaining, None))
        data = self.gallery.read_text(encoding="utf-8").split(_CURRENT)[1]
        self.assertEqual(json.loads(data.split(_END)[0]), {uid: [] for uid in items})

    def _records_prefix(self) -> bytes:
        """Build the page up to its current payload."""
        item = {
            "name": "View.render",
            "lo": 7,
            "hi": 8,
            "source": {"lines": ["    def render(self):", "        return 42"]},
            "plan": [{"start": 8}],
        }
        records = json.dumps({"items": {"a": item, "b": item}})
        before = f"Étude\r\n{_RECORDS}{records}{_END}\r\n{_CURRENT}".encode()

        return before

    def _nested_reports(self, plans: list[object]) -> Sequence[object]:
        """Report a function and its nested function in two files."""
        child = {"function": "View.render.inner", "plans": plans}
        caller = {"function": "View.render", "plans": plans}
        reports = [
            {"file": "0.py", "findings": [child, caller]},
            {"file": "1.py", "findings": [child]},
        ]

        return reports

    def test_only_the_requested_function_and_current_payload_change(self) -> None:
        """A child finding alone cannot create advice for the original caller."""
        before = self._records_prefix()
        after = f"{_END}\r\n<footer>Historical results</footer>".encode()
        original = before + b"{}" + after
        self.gallery.write_bytes(original)
        plans = [[{"start": 8, "hidden": ["</script>"]}], [{"start": 9}]]
        reports = self._nested_reports(plans)

        with mock.patch.object(
            subprocess,
            "check_output",
            side_effect=subprocess.CalledProcessError(1, "wanna-split", json.dumps(reports)),
        ):
            self.assertEqual(_REFRESH(["--check"], self.gallery), 1)
            self.assertEqual(self.gallery.read_bytes(), original)
            self.assertEqual(_REFRESH([], self.gallery), 0)
            self.assertEqual(_REFRESH(["--check"], self.gallery), 0)

        refreshed = self.gallery.read_bytes()
        self.assertTrue(refreshed.startswith(before))
        self.assertTrue(refreshed.endswith(after))
        payload = refreshed[len(before) : -len(after)]
        self.assertNotIn(b"<", payload)
        self.assertEqual(json.loads(payload), {"a": plans, "b": []})

    def test_missing_marker_stops_before_linting(self) -> None:
        """A missing marker stops the refresh before any linting."""
        self.gallery.write_bytes(b"historical results")

        with mock.patch.object(subprocess, "check_output") as run:
            with self.assertRaises(SystemExit) as error:
                _REFRESH([], self.gallery)

            run.assert_not_called()

        self.assertEqual(error.exception.code, 2)
        self.assertIn(_CURRENT, self.errors.getvalue())
        self.assertEqual(self.gallery.read_bytes(), b"historical results")

    def test_lint_errors_leave_the_gallery_untouched(self) -> None:
        """Only exit code 1 can supply a report after an unsuccessful process exit."""
        original = (_FOLDER / "index.html").read_bytes()
        self.gallery.write_bytes(original)
        error = subprocess.CalledProcessError(2, "wanna-split", b"[]")

        with (
            mock.patch.object(subprocess, "check_output", side_effect=error),
            self.assertRaises(SystemExit) as failure,
        ):
            _REFRESH([], self.gallery)

        self.assertEqual(failure.exception.code, 2)
        self.assertIn("exit status 2", self.errors.getvalue())
        self.assertEqual(self.gallery.read_bytes(), original)

    def test_missing_second_payload_never_partially_updates_the_first(self) -> None:
        """A broken final panel must leave even a stale first panel untouched."""
        empty = '{"items":{}}'
        incomplete = (
            f'{_RECORDS}{empty}{_END}{_CURRENT}{{"stale":[]}}{_END}'
            f'<script id="second" type="application/json">{empty}{_END}'
        )
        self.gallery.write_text(incomplete, encoding="utf-8")

        with self.assertRaises(SystemExit) as error:
            _REFRESH([], self.gallery)

        self.assertEqual(error.exception.code, 2)
        self.assertIn("second-current", self.errors.getvalue())
        self.assertEqual(self.gallery.read_text(encoding="utf-8"), incomplete)


def _ranges(plans: list[list[cli_report.OperationReport]]) -> tuple[tuple[int, int], ...]:
    """List the lines of each operation in the first plan."""
    return tuple((op["start"], op["end"]) for op in plans[0]) if plans else ()


def _reviewed_interface(
    operations: list[cli_report.OperationReport],
) -> list[dict[str, object]]:
    """Compare every field recorded at review time, before split codes existed."""
    result = []

    for operation in operations:
        original: dict[str, object] = dict(operation)
        original.pop("code")
        original["children"] = _reviewed_interface(operation["children"])
        result.append(original)

    return result


def _lint(*paths: pathlib.Path) -> list[cli_report.FileReport]:
    """Build the current checkout and request the same alternatives as the viewer."""
    command = ("cargo", "run", "--quiet", "-p", "wanna-split", "--")
    options = ("--json", "--maximum-plans", "3")

    return cli_report.lint((*command, *options, *paths), cwd=_FOLDER.parents[2])
