"""Check both fresh-project workflows offline using source text and wanna-split reports."""

import contextlib
import io
import json
import pathlib
import subprocess
import tempfile
import textwrap
import unittest
from collections.abc import Sequence
from typing import cast
from unittest import mock

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from . import cli_report, fresh_sample
else:
    import cli_report
    import fresh_sample


class FreshSampleTests(unittest.TestCase):
    """The fresh sample survey, run in a temporary folder."""
    def setUp(self) -> None:
        """Make a temporary work folder."""
        folder = self.enterContext(tempfile.TemporaryDirectory())
        self.work = pathlib.Path(folder).resolve()
        self.enterContext(
            mock.patch.multiple(
                fresh_sample, _WORK=self.work, _SOURCES=self.work / "sources"
            )
        )
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def _source(self, project: "fresh_sample._Project", text: str) -> pathlib.Path:
        """Use the same source tree layout as the pinned archives."""
        root = fresh_sample._SOURCES / project.name / project.commit
        path = root / project.package / "reader.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

        return path

    def test_known_projects_from_another_folder(self) -> None:
        """Another script can share the pinned projects and choose where they are."""
        project = fresh_sample._first_batch()[0]
        sources = self.work / "elsewhere"
        folder = sources / project.name / project.commit
        path = folder / project.package / "reader.py"

        def download(_: "fresh_sample._Project", target: pathlib.Path) -> None:
            self.assertEqual(target, sources)
            path.parent.mkdir(parents=True)
            path.write_text("def read():\n    pass\n", encoding="utf-8")

        with mock.patch.multiple(
            fresh_sample,
            _first_batch=lambda: (project,),
            _second_batch=tuple,
            _third_batch=tuple,
            _fetch=download,
        ):
            found = tuple(fresh_sample.find_known(sources, fetch=True))

        self.assertEqual(found, ((project.name, folder, (path,)),))

    def test_second_batch_is_disjoint_and_preserves_the_first_selection(self) -> None:
        """A rerun on eight new projects leaves the original review material alone."""
        self.assertTrue(
            {p.name for p in fresh_sample._second_batch()}.isdisjoint(
                p.name for p in fresh_sample._survey_batch()
            )
        )
        original = self.work / "sample.json"
        original.write_bytes(b"frozen")

        for project in fresh_sample._second_batch():
            self._source(project, "".join(map(_function, (12, 19, 20, 34, 35, 60))))

        fresh_sample._main(("--batch", "second"))
        self.assertEqual(original.read_bytes(), b"frozen")
        selected = json.loads((self.work / "second" / "sample.json").read_bytes())
        self.assertEqual(len(selected), 48)
        self.assertEqual(len({row["rank"] for row in selected}), 48)

        for project in fresh_sample._second_batch():
            self.assertEqual(sum(row["project"] == project.name for row in selected), 6)

    def test_third_batch_samples_new_projects_and_leaves_batch_two_alone(self) -> None:
        """The third batch uses new projects and keeps batch two."""
        earlier = fresh_sample._survey_batch() + fresh_sample._second_batch()
        latest = fresh_sample._third_batch()
        self.assertEqual(len({project.name for project in latest}), 16)
        self.assertTrue({p.name for p in latest}.isdisjoint(p.name for p in earlier))
        second = self.work / "second" / "sample.json"
        second.parent.mkdir(parents=True, exist_ok=True)
        second.write_bytes(b"preserved")

        for project in latest:
            self._source(project, "".join(map(_function, (12, 19, 20, 34, 35, 60))))

        fresh_sample._main(("--batch", "third"))
        selected = json.loads((self.work / "third" / "sample.json").read_bytes())
        self.assertEqual(len({row["rank"] for row in selected}), 96)
        self.assertEqual(second.read_bytes(), b"preserved")

    def test_selection_and_extra_recommendations(self) -> None:
        """Rank within each band first. Only the separate review admits extra flags."""
        sizes = (11, 12, 14, 16, 19, 20, 24, 30, 34, 35, 44, 50, 60, 61)

        for project in fresh_sample._first_batch():
            self._source(project, "".join(map(_function, sizes)))

        fresh_sample._main(())
        candidates = tuple(
            fresh_sample._Example(**row)
            for row in json.loads((self.work / "population.json").read_bytes())
        )
        chosen = tuple(
            fresh_sample._Example(**row)
            for row in json.loads((self.work / "sample.json").read_bytes())
        )
        self.assertEqual(len(chosen), 36)
        self.assertEqual(chosen[0].rank[:6], "04ec96")
        self.assertEqual(fresh_sample._sample(candidates[::-1]), chosen)
        self.assertFalse((self.work / "analysis.json").exists())
        plans: dict[str, list[list[cli_report.OperationReport]]] = {row.rank: [] for row in candidates}
        expected = frozenset(chosen)

        for project in fresh_sample._first_batch():
            rows = tuple(row for row in candidates if row.project == project.name)
            self.assertEqual(tuple(row.size for row in rows), sizes[1:-1])
            ranked = sorted(rows, key=lambda row: row.rank)

            for low, high in ((12, 19), (20, 34), (35, 60)):
                band = tuple(row for row in ranked if low <= row.size <= high)
                self.assertEqual(tuple(row for row in band if row in chosen), band[:2])

            remaining = tuple(row for row in ranked if row not in chosen)

            for row in remaining[1:]:
                plans[row.rank] = _finding(row.function, row.hi)["plans"]

            expected = expected.union(remaining[1:3])

        review = fresh_sample._review_items(candidates, chosen, plans)
        self.assertEqual(len(review), 48)
        self.assertEqual(frozenset(review), expected)

    def test_second_batch_keeps_changed_plans_outside_the_sample(self) -> None:
        """Reproduce the extra blind packet for a new and a withdrawn recommendation."""
        project = fresh_sample._second_batch()[0]
        self._source(
            project, "".join(map(_function, (12, 14, 15, 16, 17, 19, 20, 34, 35, 60)))
        )
        candidates = tuple(fresh_sample._examples(project))
        chosen = fresh_sample._sample(candidates, (project,))
        remaining = sorted(
            (r for r in candidates if r not in chosen), key=lambda r: r.rank
        )
        extra_a, extra_b, added, withdrawn = remaining
        before: dict[str, object] = dict.fromkeys((row.rank for row in candidates), ())

        for row in (extra_a, extra_b, withdrawn):
            before[row.rank] = _finding(row.function, row.hi)["plans"]

        after = before.copy()
        # An alternative changing on its own must not bring a function into this packet.
        after[extra_a.rank] = _finding(extra_a.function, extra_a.hi, extra_a.hi - 1)[
            "plans"
        ]
        after[added.rank] = _finding(added.function, added.hi)["plans"]
        after[withdrawn.rank] = ()
        after[chosen[0].rank] = _finding(chosen[0].function, chosen[0].hi)["plans"]
        binary = self.work / "current"
        binary.write_bytes(b"binary")

        with (
            mock.patch.object(fresh_sample, "_second_batch", return_value=(project,)),
            mock.patch.object(fresh_sample, "_plans", side_effect=(after, before)),
        ):
            fresh_sample._main(
                ("--batch", "second", "--binary", str(binary), "--previous", "old")
            )

        folder = self.work / "second"
        report = json.loads((folder / "analysis.json").read_bytes())
        self.assertCountEqual(
            report["review"], (r.rank for r in (*chosen, extra_a, extra_b))
        )
        self.assertCountEqual(report["comparisons"], (added.rank, withdrawn.rank))
        comparison = (folder / "blind" / "3.txt").read_text(encoding="utf-8")
        self.assertEqual(comparison.count("### "), 2)

        for row in (added, withdrawn):
            self.assertIn(f"### {row.rank[:6]}\n{row.lo} def read():", comparison)

        self.assertNotIn("plans", comparison)

    def test_package_and_scope_exclusions(self) -> None:
        """Skip test and vendor files, async functions and local definitions."""
        project = fresh_sample._first_batch()[0]
        source = _function(12)
        nested = textwrap.indent(source, "    ")
        path = self._source(
            project,
            "raise AssertionError('never import')\n"
            f"async {source}class Reader:\n{nested}def wrap():\n{nested}",
        )

        for relative in (
            "tests/a.py",
            "test/b.py",
            "_vendor/c.py",
            "vendor/d.py",
            "examples/e.py",
            "fixtures/f.py",
            "test_reader.py",
            "reader.pyi",
            "../outside.py",
        ):
            excluded = path.parent / relative
            excluded.parent.mkdir(exist_ok=True)
            excluded.write_text("invalid source", encoding="utf-8")

        rows = tuple(fresh_sample._examples(project))
        self.assertEqual(tuple(row.function for row in rows), ("Reader.read", "wrap"))

    def test_same_named_definitions(self) -> None:
        """A finding for the second read must leave the first one quiet."""
        project = fresh_sample._first_batch()[0]
        path = self._source(project, _function(12) * 2)
        first, second = fresh_sample._examples(project)
        finding = _finding("read", second.hi, second.hi - 1)
        reports = [{"file": str(path), "findings": [finding]}]

        with mock.patch.object(
            subprocess,
            "check_output",
            side_effect=subprocess.CalledProcessError(1, "wanna-split", json.dumps(reports)),
        ):
            plans = fresh_sample._plans(pathlib.Path("wanna-split"), (first, second))

        self.assertEqual(plans, {first.rank: [], second.rank: finding["plans"]})

    def test_lint_errors_abort_sampling_even_with_parseable_output(self) -> None:
        """An invalid input must not count as a file with no recommendations."""
        error = subprocess.CalledProcessError(2, "wanna-split", b"[]")

        with (
            mock.patch.object(subprocess, "check_output", side_effect=error),
            self.assertRaises(subprocess.CalledProcessError) as failure,
        ):
            fresh_sample._findings(pathlib.Path("wanna-split"), (self.work / "x.py",), 1)

        self.assertIs(failure.exception, error)

    def _write_sources(self) -> pathlib.Path:
        """Write one project with repeated names and several quiet ones."""
        first, *others = fresh_sample._survey_batch()
        path = self._source(
            first,
            "raise AssertionError('never import')\n"
            "def read():\n    return left\n"
            "def read():\n    value = right\n    return value\n"
            "async def prepare():\n    def nested():\n        return other\n"
            "    return nested()\n",
        )

        for project in others:
            self._source(project, "def quiet(): pass\n")

        return path

    def _read_survey(self) -> list[dict[str, object]]:
        """Check the saved totals and return the changes."""
        survey = self.work / "survey"
        summary = json.loads((survey / "summary.json").read_bytes())
        self.assertEqual(
            summary["totals"],
            {
                "files": 10,
                "definitions": 13,
                "previous_flagged": 3,
                "current_flagged": 3,
                "changed": 3,
            },
        )
        changes: list[dict[str, object]] = json.loads(
            (survey / "changes.json").read_bytes()
        )
        self.assertEqual(len(changes), 3)
        self.assertTrue(all(row["path"] == "src/click/reader.py" for row in changes))

        return changes

    def test_survey(self) -> None:
        """Include all definitions and distinguish removed, moved and added plans."""
        path = self._write_sources()

        old = (_finding("read", 3), _finding("read", 5), _finding("prepare", 10, 8))
        new = (
            _finding("read", 6),
            _finding("prepare", 10),
            _finding("prepare.nested", 9),
        )
        previous = self.work / "previous"
        current = self.work / "current"
        previous.write_bytes(b"old")
        current.write_bytes(b"new")

        def reports(command: tuple[object, ...], *, cwd: None) -> str:
            self.assertIsNone(cwd)
            binary, *options, file = command
            self.assertEqual(options, ["--json", "--maximum-plans", "1"])
            items = {previous: old, current: new}[cast("pathlib.Path", binary)]

            return json.dumps(
                [{"file": str(file), "findings": items if file == path else []}]
            )

        args = ("--survey", "--previous", str(previous), "--binary", str(current))

        for flags in ((), ("--fetch",)):
            with (
                self.subTest(flags=flags),
                mock.patch.object(subprocess, "check_output", reports),
                mock.patch.object(fresh_sample, "_fetch") as fetch,
            ):
                fresh_sample._main((*args, *flags))
                self.assertCountEqual(
                    (call.args[0] for call in fetch.call_args_list),
                    fresh_sample._survey_batch() if flags else (),
                )

        self.assertFalse((self.work / "sample.json").exists())
        changes = self._read_survey()
        self.assertEqual(
            {
                (row["function"], row["line"]): (row["previous"], row["current"])
                for row in changes
            },
            {
                ("read", 2): (old[0]["plans"][0], None),
                ("read", 4): (old[1]["plans"][0], new[0]["plans"][0]),
                ("prepare.nested", 8): (None, new[2]["plans"][0]),
            },
        )

    def _report_unknown_line(self) -> Sequence[object]:
        """Report a finding on a line that has no definition."""
        project = fresh_sample._survey_batch()[0]
        path = self._source(project, "def read(): pass\n")
        report = [{"file": str(path), "findings": [_finding("read", 2)]}]

        return report

    def test_unmatched_finding_stops_the_survey(self) -> None:
        """A stale line number should fail the comparison instead of hiding a change."""
        report = self._report_unknown_line()

        with (
            mock.patch.object(
                subprocess, "check_output", return_value=json.dumps(report)
            ),
            self.assertRaisesRegex(ValueError, "Unmatched wanna-split finding"),
        ):
            fresh_sample._main(("--survey", "--previous", "old", "--binary", "new"))

        self.assertFalse((self.work / "survey").exists())

    def test_missing_builds(self) -> None:
        """Reject incomplete comparisons before touching the cache."""
        for args in (
            ("--previous", "old"),
            ("--survey",),
            ("--survey", "--binary", "new"),
        ):
            with self.subTest(args=args), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    fresh_sample._main(args)

                self.assertEqual(error.exception.code, 2)


def _function(size: int) -> str:
    """Repeat a name and pad the body with lines that should not count."""
    return (
        'def read():\n    """Read the next value."""\n\n    # Skip padding.\n'
        + "    advance()\n" * (size - 1)
        + "    return value\n"
    )


def _finding(name: str, *lines: int) -> cli_report.Finding:
    """Represent each alternative as one single-line extraction."""
    return {
        "function": name,
        "plans": [[{"start": line, "end": line}] for line in lines],
    }


if __name__ == "__main__":
    unittest.main()
