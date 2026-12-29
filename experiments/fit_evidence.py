"""Work out how much each fact about a range should count, from boundaries people chose.

    python -B experiments/corpus.py ../rez/src --out runs/rez
    python -B experiments/corpus.py path/to/site-packages --out runs/packages
    python -B experiments/fit_evidence.py runs/rez/tune runs/packages/tune
    python -B experiments/fit_evidence.py runs/rez/tune runs/packages/tune --write

The planner lists every range that could move and that leaves nothing behind,
along with its facts. A weight is good if the author's range scores above the
other ranges of the same function and above zero, and if every range of a
caller that is already well separated stays below zero. Comparing ranges only
within their own function keeps a long function from looking worse just because
it has more ranges.

The first command prints how the weights do on modules they have not seen. Only
``--write`` changes ``weights.rs``. Never point this at a ``confirm`` half.

This needs numpy, which nothing else here does.
"""

import argparse
import dataclasses
import hashlib
import json
import pathlib
import subprocess
import typing

import numpy

_ROOT = pathlib.Path(__file__).parent.parent
_WEIGHTS = _ROOT / "wanna-split/src/splits/planner/evidence/weights.rs"
_FILES_PER_RUN = 100
_FOLDS = 5
_STEPS = 500
_LEARNING_RATE = 0.05
# Large weights on rare facts would fit single functions.
_SHRINKAGE = 1.5
# There are as many silent callers as functions to split. Count them half, or
# the best answer would be to say nothing at all.
_SILENT_SHARE = 0.5
# Splitting matters most in long functions. More lines than this add nothing.
_MOST_LINES = 60
# How much evidence is enough. A higher bar gives fewer false alarms and misses
# more. Each step of the report below shows what another bar would do.
_BAR = -0.7


_Floats = numpy.ndarray[tuple[int, ...], numpy.dtype[numpy.float64]]
_Flags = numpy.ndarray[tuple[int, ...], numpy.dtype[numpy.bool_]]


class _Candidate(typing.TypedDict):
    start: int
    end: int
    bonus: float
    facts: list[float]


class _Survey(typing.TypedDict):
    lines: int
    ranges: list[_Candidate]


class _Entry(typing.TypedDict):
    name: str
    expected: list[list[int]]


@dataclasses.dataclass(frozen=True)
class _Function:
    """The ranges that the planner allows in one function."""

    name: str
    lines: int
    ranges: tuple[tuple[int, int], ...]
    bonus: _Floats
    facts: _Floats
    is_author: _Flags
    is_caller: bool


def _run_evidence(paths: list[pathlib.Path], start: int) -> str:
    """Run the example program on one batch."""
    command = ("cargo", "run", "--quiet", "--release", "-p", "wanna-split")
    files = map(str, paths[start : start + _FILES_PER_RUN])
    output = subprocess.check_output(
        (*command, "--example", "evidence", "--", *files), cwd=_ROOT, text=True
    )

    return output


def _list_batch(
    paths: list[pathlib.Path], start: int
) -> tuple[list[str], list[str]]:
    """Ask the example program for the facts about one batch of files."""
    output = _run_evidence(paths, start)
    header, *lines = output.splitlines()
    names = json.loads(header)

    return names, lines


def _list_facts(paths: list[pathlib.Path]) -> tuple[list[str], list[_Survey]]:
    """Ask the planner about the first function of each file."""
    names: list[str] = []
    rows: list[_Survey] = []

    for start in range(0, len(paths), _FILES_PER_RUN):
        names, lines = _list_batch(paths, start)
        rows.extend(map(json.loads, lines))

    return names, rows


def _index_entries(
    folders: list[pathlib.Path],
) -> dict[str, tuple[pathlib.Path, _Entry]]:
    """Keep the first copy of each entry named by the indexes."""
    entries: dict[str, tuple[pathlib.Path, _Entry]] = {}

    for folder in folders:
        index = json.loads((folder / "index.json").read_text(encoding="utf8"))

        for number, entry in enumerate(index):
            # Two environments can hold the same package.
            path = folder.resolve() / f"{number:04}"
            entries.setdefault(entry["name"], (path, entry))

    return entries


def _read_functions(
    entries: dict[str, tuple[pathlib.Path, _Entry]],
) -> tuple[list[str], list[_Function]]:
    """Read the facts about the source and caller of every entry."""
    names: list[str] = []
    functions: list[_Function] = []

    for suffix in ("source", "caller"):
        paths = [
            path.with_name(f"{path.name}_{suffix}.py") for path, _ in entries.values()
        ]
        names, surveys = _list_facts(paths)

        for (_, entry), survey in zip(entries.values(), surveys, strict=True):
            rows = survey["ranges"]

            if not rows:
                continue

            expected = entry["expected"] if suffix == "source" else []
            ranges = tuple((row["start"], row["end"]) for row in rows)
            functions.append(
                _Function(
                    entry["name"],
                    survey["lines"],
                    ranges,
                    numpy.array([row["bonus"] for row in rows]),
                    numpy.array([row["facts"] for row in rows]),
                    numpy.array([list(one) in expected for one in ranges]),
                    suffix == "caller",
                )
            )

    return names, functions


def _read(folders: list[pathlib.Path]) -> tuple[list[str], list[_Function]]:
    """Read each function twice: with its helpers inlined and as it was."""
    entries = _index_entries(folders)

    names, functions = _read_functions(entries)

    return names, functions


def _fit(functions: list[_Function]) -> _Floats:
    """Find the weights that put the author's ranges first in their function."""
    facts = numpy.concatenate([one.facts for one in functions])
    is_author = numpy.concatenate([one.is_author for one in functions])
    owner = numpy.repeat(range(len(functions)), [len(one.ranges) for one in functions])
    scale = facts.std(0)
    scale[scale < 1e-9] = 1
    facts = facts / scale
    has_author = numpy.bincount(owner, is_author) > 0
    lines = numpy.array([min(one.lines, _MOST_LINES) for one in functions])
    importance = numpy.where(has_author, 1, _SILENT_SHARE) * lines / lines.mean()
    importance = importance[owner]

    weights = numpy.zeros(facts.shape[1])
    mean, spread = numpy.zeros_like(weights), numpy.zeros_like(weights)

    for step in range(1, _STEPS + 1):
        odds = numpy.exp(numpy.clip(facts @ weights, -30, 30))
        # Saying nothing is always one of the choices, with odds of one.
        others = 1 + numpy.bincount(owner, odds * ~is_author)
        total = others[owner] + odds
        pull = numpy.bincount(owner, is_author / total)
        pull = numpy.where(has_author, pull, 1 / others)
        error = numpy.where(is_author, odds / total - 1, odds * pull[owner])
        slope = facts.T @ (error * importance) + _SHRINKAGE * weights
        mean = 0.9 * mean + 0.1 * slope
        spread = 0.999 * spread + 0.001 * slope**2
        pace = numpy.sqrt(spread / (1 - 0.999**step)) + 1e-9
        weights -= _LEARNING_RATE * mean / (1 - 0.9**step) / pace

    return weights / scale


def _fold(function: _Function) -> int:
    """Keep the functions of one module together."""
    module = function.name.rsplit(":", 1)[0]

    return hashlib.sha256(module.encode()).digest()[1] % _FOLDS


def _choose(function: _Function, scores: _Floats) -> list[tuple[int, int]]:
    """Pick the disjoint ranges with the highest total, as the planner does."""
    order = sorted(
        (at for at, score in enumerate(scores) if score > 0),
        key=lambda at: function.ranges[at][1],
    )
    best: list[tuple[float, tuple[int, ...]]] = [(0, ())]

    for place, at in enumerate(order):
        start = function.ranges[at][0]
        before = sum(function.ranges[other][1] < start for other in order[:place])
        total, chosen = best[before]
        best.append(max(best[-1], (total + scores[at], (*chosen, at))))

    return [function.ranges[at] for at in best[-1][1]]


def _report(
    functions: list[_Function], weights: list[_Floats], bar: float
) -> None:
    """Score each module with weights fitted on the other modules."""
    found = wrong = noisy = 0

    for one in functions:
        picked = _choose(one, one.facts @ weights[_fold(one)] + one.bonus - bar)
        wanted = {pair for pair, right in zip(one.ranges, one.is_author) if right}
        found += len(wanted.intersection(picked))
        wrong += len(set(picked) - wanted)
        noisy += one.is_caller and bool(picked)

    print(
        f"bar {bar:5}: found {found}, not the author's {wrong}, callers disturbed {noisy}"
    )


def _write(names: list[str], weights: _Floats) -> None:
    # The first fact is always one, so its weight can hold the bar.
    weights = weights - _BAR * numpy.eye(len(weights))[0]
    lines = [f"    {weight:.2f}, // {name}" for name, weight in zip(names, weights)]
    text = "\n".join(
        [
            "//! Written by `experiments/fit_evidence.py`. Run it again instead of editing.",
            f"pub(super) const WEIGHTS: [f64; {len(names)}] = [",
            *lines,
            "];",
            "",
        ]
    )
    _WEIGHTS.write_text(text, encoding="utf8", newline="\n")
    subprocess.check_call(("rustfmt", str(_WEIGHTS)))


def _parse_arguments() -> argparse.Namespace:
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    parser.add_argument("folders", type=pathlib.Path, nargs="+")
    parser.add_argument("--write", action="store_true")
    namespace = parser.parse_args()

    return namespace


def _report_bars(functions: list[_Function]) -> None:
    """Fit each fold and report the scores near the current bar."""
    weights = [
        _fit([one for one in functions if _fold(one) != fold]) for fold in range(_FOLDS)
    ]

    for step in (-0.5, -0.25, 0, 0.25, 0.5):
        _report(functions, weights, _BAR + step)


def _main() -> None:
    """Print how well the weights carry over, and save them if asked to."""
    namespace = _parse_arguments()
    names, functions = _read(namespace.folders)
    _report_bars(functions)

    if namespace.write:
        _write(names, _fit(functions))


if __name__ == "__main__":
    _main()
