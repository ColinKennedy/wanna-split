"""Sample pinned Python projects offline, without executing their code."""

from __future__ import annotations

import argparse
import ast
import dataclasses
import functools
import hashlib
import io
import itertools
import json
import pathlib
import urllib.request
import zipfile
from collections import Counter
from collections.abc import Iterator, Mapping
from concurrent.futures import ThreadPoolExecutor
from typing import cast

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from . import cli_report
else:
    import cli_report

_WORK = pathlib.Path(__file__).resolve().parents[1] / "runs" / "fresh-python"
_SOURCES = _WORK / "sources"
_Plans = list[list["cli_report.OperationReport"]]
_Findings = dict[pathlib.Path, list["cli_report.Finding"]]

_SIZES = ((12, 19), (20, 34), (35, 60))
_EXCLUDED = frozenset(("tests", "test", "_vendor", "vendor", "examples", "fixtures"))
_SEED = "rtb-fresh-python-1"


@dataclasses.dataclass(frozen=True)
class _Project:
    """Restrict each snapshot to its production package."""

    name: str
    commit: str
    package: str




@dataclasses.dataclass(frozen=True)
class _Example:
    """Keep original line numbers so a plan can be checked against the full file."""

    project: str
    commit: str
    path: str
    function: str
    lo: int
    hi: int
    size: int
    rank: str


@functools.cache
def _first_batch() -> tuple[_Project, ...]:
    """The six projects of the first batch."""
    return (
        _Project("pallets/click", "fb0a8e1a6283e5267478120a6cc0a01909fff3b0", "src/click"),
        _Project("encode/httpx", "e347fb5e93b91f7cf63a575f595f33db8d90fe20", "httpx"),
        _Project(
            "pypa/packaging", "219904a1428b96bf7031d11738dc45b42c241b2b", "src/packaging"
        ),
        _Project("Textualize/rich", "7d1483398facc2a90e7dd247cf5a355980fb2d97", "rich"),
        _Project(
            "pytest-dev/pytest", "eccdf3e55b5701fc05ac7b0361fb377b65b07695", "src/_pytest"
        ),
        _Project("yaml/pyyaml", "a93e028b5f193cbd80e188f983fa2ff8d30c02f2", "lib/yaml"),
    )


@functools.cache
def _second_batch() -> tuple[_Project, ...]:
    """The eight projects of the second batch."""
    return (
        _Project("psf/requests", "411597aec6a58dd07c89e27edfd3c092fc5a9cb8", "src/requests"),
        _Project("pallets/flask", "49943b5a94413a530761350f04e896f76e8d620e", "src/flask"),
        _Project(
            "pydantic/pydantic", "9b7d695f1a77d838387f71b3051546bc5a7b918e", "pydantic"
        ),
        _Project(
            "networkx/networkx", "b8ddbea92fd41f6c6086d73197922bceed6d9924", "networkx"
        ),
        _Project(
            "python-poetry/poetry", "142d70d104cbec65db28619e5468496158f3584b", "src/poetry"
        ),
        _Project(
            "python-attrs/attrs", "bc28ba9b990378ae74de9243aba5adcad562f9f7", "src/attr"
        ),
        _Project(
            "sqlalchemy/sqlalchemy",
            "f33348ac54a4a406ceb1031050d389d9ad0c05c6",
            "lib/sqlalchemy",
        ),
        _Project(
            "fonttools/fonttools",
            "2191a70e03309b5ff8372a30e4f842c954edb8b7",
            "Lib/fontTools",
        ),
    )


@functools.cache
def _third_batch() -> tuple[_Project, ...]:
    """The sixteen projects of the third batch."""
    return (
        _Project("PyCQA/astroid", "9cf1f2d5672b4a6f52fbf283c7d367fe3ef07447", "astroid"),
        _Project("python-babel/babel", "9406446c506924122ae8766e2ae891bb671a8e97", "babel"),
        _Project("psf/black", "f958484d6643629abad0bed06a971d19e323ad3e", "src/black"),
        _Project("pypa/hatch", "8ba1ac26edf0f088dc5d4efd69d8c70cd33c1737", "src/hatch"),
        _Project("pallets/jinja", "b09c8735acaa4c2672efd24a254c417c161c0ded", "src/jinja2"),
        _Project("mkdocs/mkdocs", "2862536793b3c67d9d83c33e0dd6d50a791928f8", "mkdocs"),
        _Project(
            "more-itertools/more-itertools",
            "a49d0c5db3087f8788b0c0c9cf11769e1240850d",
            "more_itertools",
        ),
        _Project(
            "python-pillow/Pillow", "41b6b009beb5864cb0fb09611bde7618fb63657d", "src/PIL"
        ),
        _Project(
            "pygments/pygments", "20a546bcd3567d637bac057203fc156a9e5823a6", "pygments"
        ),
        _Project(
            "pyparsing/pyparsing", "0c614e2d8a1d0d15e7b88b577dc71d0280210b0e", "pyparsing"
        ),
        _Project("py-pdf/pypdf", "94bc845ca04d1cf417a27fecad2a6352a4d71d2a", "pypdf"),
        _Project("scrapy/scrapy", "7fe6b3c90a273d1a749fbb363731e9c9361d17bc", "scrapy"),
        _Project(
            "sqlfluff/sqlfluff", "21d6547ddf0b1088584e4384cc12b79184a96187", "src/sqlfluff"
        ),
        _Project("tqdm/tqdm", "58cfdc637a73d96aa9b0869438727e6eb1e47585", "tqdm"),
        _Project(
            "pallets/werkzeug", "48d43973bb934b4dd918a071f88c59deea84fdf0", "src/werkzeug"
        ),
        _Project("pydata/xarray", "f1c1ba772c82b8568e7ab07a59c4dbd95bab60df", "xarray"),
    )


@functools.cache
def _survey_batch() -> tuple[_Project, ...]:
    """The projects that the survey compares."""
    return _first_batch() + (
        _Project("django/django", "bb4be85f88aa6535bcebf2cf2f7ea5661d8b45b5", "django"),
        _Project("sphinx-doc/sphinx", "456bf308c6fdf530a7f3e03098462470381bca93", "sphinx"),
        _Project(
            "scikit-learn/scikit-learn",
            "d7914e80432c3d0ae44911ab67b4aeb0e3c2d391",
            "sklearn",
        ),
        _Project("pandas-dev/pandas", "e398c4f39b69f77267604d3497d8a5d25175c459", "pandas"),
    )


def _eligible(path: pathlib.PurePosixPath, project: _Project) -> bool:
    """Omit tests, vendored libraries and sample programs."""
    return (
        path.is_relative_to(project.package)
        and path.suffix == ".py"
        and not _EXCLUDED.intersection(path.parts)
        and not path.name.startswith("test_")
    )


def _fetch(project: _Project, sources: pathlib.Path | None = None) -> None:
    """Copy only Python sources and distribution notices into the local cache."""
    url = f"https://codeload.github.com/{project.name}/zip/{project.commit}"
    folder = ((sources or _SOURCES) / project.name / project.commit).resolve()

    with urllib.request.urlopen(url, timeout=60) as response:
        archive = response.read(60_000_000)

    with zipfile.ZipFile(io.BytesIO(archive)) as snapshot:
        for entry in snapshot.infolist():
            source = pathlib.PurePosixPath(entry.filename)

            if entry.is_dir() or not source.parts[0].endswith(project.commit):
                continue

            path = pathlib.PurePosixPath(*source.parts[1:])
            notice = len(path.parts) == 1 and path.name.lower().startswith(
                ("license", "licence", "notice", "copying", "authors")
            )

            if not _eligible(path, project) and not notice:
                continue

            destination = (folder / path).resolve()

            if not destination.is_relative_to(folder) or entry.file_size > 5_000_000:
                raise ValueError(f"Unexpected entry in {project.name}: {path}")

            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(snapshot.read(entry))


def _definitions(
    tree: ast.AST, prefix: tuple[str, ...] = (), *, survey: bool = False
) -> Iterator[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef]]:
    """Match wanna-split's dotted names. Only the survey includes nested and async functions."""
    for node in ast.iter_child_nodes(tree):
        scope = prefix

        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            scope = (*prefix, node.name)

        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if survey or isinstance(node, ast.FunctionDef):
                yield ".".join(scope), node

            if not survey:
                continue

        yield from _definitions(node, scope, survey=survey)


def _files(
    project: _Project, sources: pathlib.Path | None = None
) -> tuple[pathlib.Path, ...]:
    """Use the same package boundaries for cached and newly downloaded snapshots."""
    folder = (sources or _SOURCES) / project.name / project.commit
    paths = tuple(
        sorted(
            path
            for path in folder.rglob("*.py")
            if _eligible(pathlib.PurePosixPath(path.relative_to(folder)), project)
        )
    )

    if not paths:
        raise ValueError(f"Missing snapshot for {project.name}. Run with --fetch.")

    return paths


def find_known(
    sources: pathlib.Path | None = None, *, fetch: bool = False
) -> Iterator[tuple[str, pathlib.Path, tuple[pathlib.Path, ...]]]:
    """List the name, folder and modules of each project in the three batches.

    ``sources`` is where the snapshots are, ``runs/fresh-python/sources`` unless
    it is given. With ``fetch`` they are downloaded first.
    """
    projects = _first_batch() + _second_batch() + _third_batch()

    if fetch:
        with ThreadPoolExecutor(max_workers=4) as pool:
            tuple(pool.map(_fetch, projects, itertools.repeat(sources)))

    for project in projects:
        folder = (sources or _SOURCES) / project.name / project.commit

        yield project.name, folder, _files(project, sources)


def _examples(project: _Project) -> Iterator[_Example]:
    """Measure nonblank, noncomment body lines outside the docstring."""
    folder = _SOURCES / project.name / project.commit

    for path in _files(project):
        relative = path.relative_to(folder).as_posix()
        text = path.read_text(encoding="utf-8-sig")
        lines = text.splitlines()

        for name, node in _definitions(ast.parse(text, relative)):
            first = node.body[0].lineno

            if ast.get_docstring(node) is not None:
                first = cast("int", node.body[0].end_lineno) + 1

            end = cast("int", node.end_lineno)
            size = sum(
                bool(line.strip()) and not line.lstrip().startswith("#")
                for line in lines[first - 1 : end]
            )

            if not 12 <= size <= 60 or end - node.lineno >= 120:
                continue

            key = f"{_SEED}:{project.name}:{project.commit}:{relative}:{name}:{node.lineno}"
            rank = hashlib.sha256(key.encode()).hexdigest()

            yield _Example(
                project.name,
                project.commit,
                relative,
                name,
                node.lineno,
                end,
                size,
                rank,
            )


def _sample(
    candidates: tuple[_Example, ...], projects: tuple[_Project, ...] = _first_batch()
) -> tuple[_Example, ...]:
    """Take two per project and size band before asking wanna-split for any plans."""
    selected = []

    for project in projects:
        for low, high in _SIZES:
            group = tuple(
                row
                for row in candidates
                if row.project == project.name and low <= row.size <= high
            )

            if len(group) < 2:
                raise ValueError(
                    f"Not enough functions in {project.name} at {low}–{high}"
                )

            selected.extend(sorted(group, key=lambda row: row.rank)[:2])

    return tuple(sorted(selected, key=lambda row: row.rank))


def _path(row: _Example) -> pathlib.Path:
    """Locate a definition in the unmodified file seen by the CLI."""
    return _SOURCES / row.project / row.commit / row.path


def _findings(
    binary: pathlib.Path, paths: tuple[pathlib.Path, ...], maximum: int
) -> _Findings:
    """Run wanna-split on complete files and require one report per path in input order."""
    findings: _Findings = {}

    for batch in itertools.batched(paths, 12):
        reports = cli_report.lint(
            (binary.resolve(), "--json", "--maximum-plans", str(maximum), *batch)
        )

        for path, report in zip(batch, reports, strict=True):
            if pathlib.Path(report["file"]) != path:
                raise ValueError(f"Unexpected report for {path}")

            findings[path] = report["findings"]

    return findings


def _match(
    findings: _Findings, path: pathlib.Path, function: str, lo: int, hi: int
) -> _Plans:
    """Disambiguate repeated names using the first plan's source range."""
    matches = tuple(
        item["plans"]
        for item in findings[path]
        if item["function"] == function
        and lo <= item["plans"][0][0]["start"] <= item["plans"][0][-1]["end"] <= hi
    )

    if len(matches) > 1:
        raise ValueError(f"Ambiguous definition {function} in {path}")

    return matches[0] if matches else []


def _plans(
    binary: pathlib.Path, candidates: tuple[_Example, ...]
) -> dict[str, _Plans]:
    """Keep up to three alternatives for each eligible review item."""
    findings = _findings(binary, tuple(sorted({_path(row) for row in candidates})), 3)

    return {
        row.rank: _match(findings, _path(row), row.function, row.lo, row.hi)
        for row in candidates
    }


def _review_items(
    candidates: tuple[_Example, ...],
    chosen: tuple[_Example, ...],
    plans: dict[str, _Plans],
    projects: tuple[_Project, ...] = _first_batch(),
) -> tuple[_Example, ...]:
    """Keep two extra recommendations per project out of the independent sample."""
    extra: list[_Example] = []

    for project in projects:
        remaining = (
            row
            for row in candidates
            if row.project == project.name and row not in chosen and plans[row.rank]
        )
        extra.extend(sorted(remaining, key=lambda row: row.rank)[:2])

    return tuple(sorted((*chosen, *extra), key=lambda row: row.rank))


def _blind_sources(
    examples: tuple[_Example, ...], folder: pathlib.Path, start: int = 1
) -> int:
    """Give readers only anonymous IDs, line numbers and the original Python."""
    directory = folder / "blind"
    directory.mkdir(exist_ok=True)
    index = start - 1

    for index, batch in enumerate(itertools.batched(examples, 6), start):
        excerpts = []

        for row in batch:
            lines = _path(row).read_text(encoding="utf-8-sig").splitlines()
            numbered = "\n".join(
                f"{i} {lines[i - 1]}" for i in range(row.lo, row.hi + 1)
            )
            excerpts.append(f"### {row.rank[:6]}\n{numbered}")

        (directory / f"{index}.txt").write_text("\n\n".join(excerpts), encoding="utf-8")

    return index + 1


def _analyze(
    candidates: tuple[_Example, ...],
    chosen: tuple[_Example, ...],
    binary: pathlib.Path,
    previous: pathlib.Path | None,
    projects: tuple[_Project, ...],
    folder: pathlib.Path,
) -> None:
    """Save findings separately from the source-only selection and blind reviews."""
    current = _plans(binary, candidates)
    selected = _review_items(candidates, chosen, current, projects)
    prior = _plans(previous, candidates) if previous else None
    comparisons: tuple[_Example, ...] = ()
    results: dict[str, object] = {
        "snapshot": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "plans": current,
        "previous": prior,
        "review": tuple(row.rank for row in selected),
    }

    if projects in (_second_batch(), _third_batch()) and prior is not None:
        # Keep the difference sample separate even when a changed function
        # already earned a place in the independent or extra set.
        comparisons = tuple(
            row
            for row in candidates
            if current[row.rank][:1] != prior[row.rank][:1] and row not in selected
        )
        results["comparisons"] = tuple(row.rank for row in comparisons)

    reviewed = (*selected, *comparisons)

    if len({row.rank[:6] for row in reviewed}) != len(reviewed):
        raise ValueError("Duplicate blind review identifier")

    (folder / "analysis.json").write_bytes(json.dumps(results, indent=2).encode())
    next_batch = _blind_sources(selected, folder)
    _blind_sources(comparisons, folder, next_batch)
    print("review", len(reviewed))
    print("flagged", sum(map(bool, current.values())))
    print("independent flagged", sum(bool(current[row.rank]) for row in chosen))

    if prior is not None:
        print(
            "changed first plan", sum(current[k][:1] != prior[k][:1] for k in current)
        )


def _index_plans(
    findings: _Findings,
    path: pathlib.Path,
    definitions: tuple[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef], ...],
) -> dict[tuple[str, int], list[cli_report.OperationReport]]:
    """Find the first plan of each definition that has one."""
    plans: dict[tuple[str, int], list[cli_report.OperationReport]] = {}

    for name, node in definitions:
        end = cast("int", node.end_lineno)
        matches = _match(findings, path, name, node.lineno, end)

        if matches:
            plans[name, node.lineno] = matches[0]

    return plans


def _first_plans(
    findings: _Findings,
    path: pathlib.Path,
    definitions: tuple[tuple[str, ast.FunctionDef | ast.AsyncFunctionDef], ...],
) -> dict[tuple[str, int], list[cli_report.OperationReport]]:
    """Index by definition line so a moved split still counts as one change."""
    plans = _index_plans(findings, path, definitions)

    if len(plans) != len(findings[path]):
        raise ValueError(f"Unmatched wanna-split finding in {path}")

    return plans


def _compare_builds(
    project: _Project, previous: pathlib.Path, binary: pathlib.Path
) -> tuple[dict[str, int], list[dict[str, object]]]:
    """Run both builds on a project and list the plans that differ."""
    paths = _files(project)
    folder = _SOURCES / project.name / project.commit
    before = _findings(previous, paths, 1)
    after = _findings(binary, paths, 1)
    count = 0
    changes: list[dict[str, object]] = []

    for path in paths:
        tree = ast.parse(path.read_bytes(), filename=str(path))
        definitions = tuple(_definitions(tree, survey=True))
        count += len(definitions)
        old = _first_plans(before, path, definitions)
        new = _first_plans(after, path, definitions)

        for key in sorted(old.keys() | new.keys()):
            if old.get(key) == new.get(key):
                continue

            name, line = key
            changes.append(
                {
                    "project": project.name,
                    "path": path.relative_to(folder).as_posix(),
                    "function": name,
                    "line": line,
                    "previous": old.get(key),
                    "current": new.get(key),
                }
            )

    counts = {
        "files": len(paths),
        "definitions": count,
        "previous_flagged": sum(map(len, before.values())),
        "current_flagged": sum(map(len, after.values())),
        "changed": len(changes),
    }

    return counts, changes


def _survey_project(
    project: _Project, previous: pathlib.Path, binary: pathlib.Path
) -> tuple[dict[str, int], tuple[dict[str, object], ...]]:
    """Count all definitions, including those with no recommendation from either build."""
    counts, changes = _compare_builds(project, previous, binary)

    return counts, tuple(changes)


def _write_survey(
    changes: list[dict[str, object]],
    directory: pathlib.Path,
    summary: Mapping[str, object],
) -> None:
    """Save the summary and the changed plans."""
    for name, data in (("summary", summary), ("changes", changes)):
        (directory / f"{name}.json").write_bytes(
            (json.dumps(data, indent=2) + "\n").encode()
        )


def _survey(
    previous: pathlib.Path,
    binary: pathlib.Path,
    repositories: tuple[_Project, ...],
    folder: pathlib.Path,
) -> None:
    """Keep the comparison of all definitions separate from the blind review files."""
    projects = {}
    totals: Counter[str] = Counter()
    changes: list[dict[str, object]] = []

    for project in repositories:
        counts, changed = _survey_project(project, previous, binary)
        projects[project.name] = {"commit": project.commit, **counts}
        totals.update(counts)
        changes.extend(changed)
        print(project.name, counts, flush=True)

    summary = {
        "previous_sha256": hashlib.sha256(previous.read_bytes()).hexdigest(),
        "current_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "projects": projects,
        "totals": totals,
    }
    directory = folder / "survey"
    directory.mkdir(parents=True, exist_ok=True)

    _write_survey(changes, directory, summary)

    print("total", dict(totals))


def _parse_options(argv: tuple[str, ...] | None) -> argparse.Namespace:
    """Read the command line and reject options that need others."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "By default, write population.json and sample.json in runs/fresh-python/ "
            "before running wanna-split. Select two functions per project in each size band "
            "(12-19, 20-34, 35-60 body lines). With --binary, also write analysis.json "
            "and blind/ with up to two extra flagged functions per project. "
            "The survey writes only survey/summary.json and survey/changes.json."
        ),
    )
    parser.add_argument(
        "--fetch", action="store_true", help="Download pinned sources before analysis"
    )
    parser.add_argument(
        "--binary",
        type=pathlib.Path,
        help="Run this wanna-split executable on the original files",
    )
    parser.add_argument(
        "--previous",
        type=pathlib.Path,
        help="Compare first plans. Include additional changes in separate blind files.",
    )
    parser.add_argument(
        "--survey",
        action="store_true",
        help="Compare first plans across all definitions in this batch. "
        "Requires --binary and --previous.",
    )
    parser.add_argument(
        "--batch",
        choices=("first", "second", "third"),
        default="first",
        help="Select six projects (ten for --survey), eight in batch two or sixteen in batch three.",
    )
    options = parser.parse_args(argv)

    if options.previous and not options.binary:
        parser.error("--previous requires --binary")

    if options.survey and not (options.binary and options.previous):
        parser.error("--survey requires --binary and --previous")

    return options


def _main(argv: tuple[str, ...] | None = None) -> None:
    """Select the independent sample before analysis, or compare two builds in full."""
    options = _parse_options(argv)

    projects: tuple[_Project, ...] = (
        _survey_batch() if options.survey else _first_batch()
    )
    folder = _WORK

    if options.batch != "first":
        projects = _second_batch() if options.batch == "second" else _third_batch()
        folder = _WORK / options.batch

    folder.mkdir(parents=True, exist_ok=True)

    if options.fetch:
        with ThreadPoolExecutor(max_workers=4) as pool:
            tuple(pool.map(_fetch, projects))

    if options.survey:
        _survey(options.previous, options.binary, projects, folder)

        return

    candidates = tuple(row for project in projects for row in _examples(project))
    chosen = _sample(candidates, projects)

    for name, records in (("population", candidates), ("sample", chosen)):
        payload = tuple(dataclasses.asdict(item) for item in records)
        (folder / f"{name}.json").write_bytes(
            (json.dumps(payload, indent=2) + "\n").encode()
        )
        print(name, len(records))

    if options.binary:
        _analyze(candidates, chosen, options.binary, options.previous, projects, folder)


if __name__ == "__main__":
    _main()
