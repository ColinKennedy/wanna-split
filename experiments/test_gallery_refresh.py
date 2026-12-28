"""Refresh a temporary gallery without running any of its Python snippets."""

import contextlib
import io
import json
import pathlib
import runpy
import subprocess
import tempfile
import unittest
from unittest import mock

_FOLDER = pathlib.Path(__file__).parent / "results" / "colin-kennedy"
_GALLERY_TOOLS = runpy.run_path(str(_FOLDER / "refresh.py"))
_REFRESH = _GALLERY_TOOLS["main"]
_MODULE = _GALLERY_TOOLS["_module"]
_RECORDS = '<script id="records" type="application/json">'
_CURRENT = '<script id="current" type="application/json">'
_END = "</script>"


def _lint(*paths: pathlib.Path) -> list[dict]:
    """Build the current checkout and request the same alternatives as the viewer."""
    command = ("cargo", "run", "--quiet", "-p", "read-that-back", "--")
    options = ("--json", "--maximum-plans", "3")
    output = subprocess.check_output(
        (*command, *options, *paths), cwd=_FOLDER.parents[2]
    )
    return json.loads(output)


class GalleryRefreshTests(unittest.TestCase):
    def setUp(self) -> None:
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.gallery = pathlib.Path(folder) / "index.html"
        self.errors = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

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
                plans = next(
                    (f["plans"] for f in report["findings"] if f["function"] == name),
                    [],
                )
                self.assertEqual(plans, current[uid])
                if uid not in expected:
                    continue
                first = plans[0] if plans else ()
                self.assertEqual(
                    tuple((op["start"], op["end"]) for op in first), expected[uid]
                )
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

    def test_menu_walk_needs_no_further_split_after_extraction(self) -> None:
        """A second run should leave the new caller and its helper alone."""
        reviewed = json.loads((_FOLDER / "revisions.json").read_bytes())
        (trial,) = reviewed["trials"]["ce577d"]
        path = self.gallery.with_name("walk.py")
        path.write_text(trial["versions"]["guided"], encoding="utf-8")
        (report,) = _lint(path)
        self.assertEqual(report["findings"], [])

    def test_gallery_displays_the_reviewed_edits_and_keeps_failed_trials_separate(
        self,
    ) -> None:
        """Never count an observed behavior change as a readability win."""
        page = (_FOLDER / "index.html").read_text(encoding="utf-8")
        marker = '<script id="followups" type="application/json">'
        followups = json.loads(page.split(marker)[1].split(_END)[0])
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
        """Check the files supplied to RTB against the embedded source records."""
        html = (_FOLDER / "index.html").read_text(encoding="utf-8")
        records = html.split(_RECORDS)[1].split(_END)[0]
        items = json.loads(records)["items"]
        self.assertEqual(len(items), 160)
        remaining = iter(items.values())
        self.gallery.write_text(
            f"{_RECORDS}{records}{_END}{_CURRENT}{{}}{_END}", encoding="utf-8"
        )

        def inspect(command, *, cwd):
            binary, *options = command[:4]
            self.assertEqual(binary, pathlib.Path("my-linter").resolve())
            self.assertEqual(options, ["--json", "--maximum-plans", "3"])
            for name in command[4:]:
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

    def test_only_the_requested_function_and_current_payload_change(self) -> None:
        """A child finding alone cannot create advice for the original caller."""
        item = {
            "name": "View.render",
            "lo": 7,
            "hi": 8,
            "source": {"lines": ["    def render(self):", "        return 42"]},
            "plan": [{"start": 8}],
        }
        records = json.dumps({"items": {"a": item, "b": item}})
        before = f"Étude\r\n{_RECORDS}{records}{_END}\r\n{_CURRENT}".encode()
        after = f"{_END}\r\n<footer>Historical results</footer>".encode()
        original = before + b"{}" + after
        self.gallery.write_bytes(original)
        plans = [[{"start": 8, "hidden": ["</script>"]}], [{"start": 9}]]
        child = {"function": "View.render.inner", "plans": plans}
        caller = {"function": "View.render", "plans": plans}
        reports = [
            {"file": "0.py", "findings": [child, caller]},
            {"file": "1.py", "findings": [child]},
        ]
        with mock.patch.object(
            subprocess, "check_output", return_value=json.dumps(reports)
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
        self.gallery.write_bytes(b"historical results")
        with mock.patch.object(subprocess, "check_output") as run:
            with self.assertRaises(SystemExit) as error:
                _REFRESH([], self.gallery)
            run.assert_not_called()
        self.assertEqual(error.exception.code, 2)
        self.assertIn(_CURRENT, self.errors.getvalue())
        self.assertEqual(self.gallery.read_bytes(), b"historical results")
