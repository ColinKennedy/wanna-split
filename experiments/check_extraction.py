"""Run each case before and after wanna-split's suggestions are carried out.

``python -B check_extraction.py wanna-split`` asks the wanna-split executable about every case
and moves each suggested range into a helper with ``extract``. The result has to
pass the scenarios of the case with the same results, errors, changed arguments
and external calls as before. It does the same for the ranges that the authors
chose, with the interface that ``extract`` works out for them, because wanna-split only
reports an interface for a range that it suggests.
"""

import ast
import collections.abc
import concurrent.futures
import itertools
import json
import pathlib
import runpy
import sys
import tempfile
import typing

import check_recovery
import check_rez
import extract
from inline import CASES, ROOT, recovery_cases

_Plan = tuple[extract.Operation, ...]

_FLAGS = tuple(itertools.product((False, True), repeat=3))


class _Outcome(typing.NamedTuple):
    """How many programs were tried, which ones differ and what never moved."""

    total: int
    failures: tuple[str, ...]
    refusals: tuple[str, ...] = ()


def _observe_flags(
    case: str, path: pathlib.Path, flags: tuple[bool, ...]
) -> tuple[object, ...]:
    """Include the errors that ``check_rez`` leaves alone, such as a lost name."""
    try:
        return check_rez.observe(path, case, flags)
    except Exception as error:  # noqa: BLE001 - a broken helper can raise anything
        return type(error), error.args


def _observe(case: str, path: pathlib.Path) -> tuple[object, ...]:
    """Collect everything a caller could notice in every scenario of a case."""
    if case in CASES:
        return tuple(_observe_flags(case, path, flags) for flags in _FLAGS)

    behavior = runpy.run_path(str(ROOT / case / "behavior.py"))

    return tuple(
        check_recovery.observe(path, behavior["prepare"], scenario)[0]
        for scenario in behavior["SCENARIOS"]
    )


def _name_entry_point(source: str) -> str:
    """Name the first function of a case like wanna-split does, e.g. ``Registry.find``."""
    first = next(
        node
        for node in ast.parse(source).body
        if isinstance(node, (ast.FunctionDef, ast.ClassDef))
    )

    if isinstance(first, ast.FunctionDef):
        return first.name

    method = next(node for node in first.body if isinstance(node, ast.FunctionDef))

    return f"{first.name}.{method.name}"


def _find_differences(
    case: str, candidates: collections.abc.Sequence[str]
) -> tuple[str, ...]:
    """Describe the first difference of each candidate, or give an empty text."""
    expected = _observe(case, ROOT / case / "source.py")
    differences = []

    with tempfile.TemporaryDirectory() as folder:
        for index, candidate in enumerate(candidates):
            path = pathlib.Path(folder) / f"candidate_{index}.py"
            path.write_text(candidate, encoding="utf8")
            actual = _observe(case, path)
            differences.append(
                next(
                    (
                        f"scenario {number}\nexpected {old}\nactual   {new}"
                        for number, (old, new) in enumerate(
                            zip(expected, actual, strict=True)
                        )
                        if old != new
                    ),
                    "",
                )
            )

    return tuple(differences)


def _join(outcomes: collections.abc.Iterable[_Outcome]) -> _Outcome:
    totals, failures, refusals = zip(*outcomes, strict=True)
    chain = itertools.chain.from_iterable

    return _Outcome(sum(totals), tuple(chain(failures)), tuple(chain(refusals)))


def _try_plans(
    case: str, function: str, plans: collections.abc.Sequence[_Plan]
) -> _Outcome:
    """Carry out each plan for one function by itself and compare the behavior."""
    source = (ROOT / case / "source.py").read_text(encoding="utf8")
    names, programs, refusals = [], [], []

    for plan in plans:
        name = f"{case}:{'; '.join(map(str, plan))}"

        try:
            programs.append(extract.extract(source, function, plan))
            names.append(name)
        except extract.Refused as error:
            refusals.append(f"{name}: {error}")

    failures = tuple(
        f"{name}: {difference}"
        for name, difference in zip(
            names, _find_differences(case, programs), strict=True
        )
        if difference
    )

    return _Outcome(len(plans), failures, tuple(refusals))


def _try_suggestion(suggestion: extract.Suggestion) -> _Outcome:
    """Try each range alone, also a nested one, and then the plan as a whole."""
    single = (
        (operation._replace(children=()),)
        for outer in suggestion.operations
        for operation in outer.flatten()
    )
    plans = (*single, suggestion.operations)

    return _try_plans(suggestion.path.parent.name, suggestion.function, plans)


def _try_boundaries(case: str) -> _Outcome:
    """Try the ranges that ``expected.json`` lists for one case."""
    source = (ROOT / case / "source.py").read_text(encoding="utf8")
    name = _name_entry_point(source)
    ranges = json.loads((ROOT / case / "expected.json").read_text()).values()
    plans, refusals = [], []

    for start, end in ranges:
        try:
            found = extract.find_interface(source, name, start, end)
        except extract.Refused as error:
            refusals.append(f"{case}:{start}-{end}: {error}")

            continue

        plans.append((extract.Operation(start, end, found.inputs, found.outputs),))

    outcome = _try_plans(case, name, plans)

    return outcome._replace(total=len(ranges), refusals=(*refusals, *outcome.refusals))


def _check_suggestions(command: tuple[str, ...]) -> _Outcome:
    """Carry out each suggestion that wanna-split makes for a case."""
    paths = tuple(ROOT / case / "source.py" for case in recovery_cases())
    suggestions = extract.suggest(command, paths)

    if not suggestions:
        return _Outcome(0, ())

    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        return _join(pool.map(_try_suggestion, suggestions))


def _check_boundaries() -> _Outcome:
    """Carry out what the authors chose, whether or not wanna-split suggests it."""
    with concurrent.futures.ProcessPoolExecutor(8) as pool:
        return _join(pool.map(_try_boundaries, recovery_cases()))


def _main() -> None:
    """Report on the suggestions of one wanna-split executable and on the authors' ranges."""
    results = (
        ("suggested", _check_suggestions((extract.find_program(sys.argv[1]),))),
        ("author", _check_boundaries()),
    )

    for name, outcome in results:
        print(
            f"{name}: {outcome.total} rewrites, "
            f"{len(outcome.failures)} behave differently, "
            f"{len(outcome.refusals)} cannot move"
        )

        for text in (*outcome.failures, *outcome.refusals):
            print(f"  {text}")

    raise SystemExit(
        any(outcome.failures or outcome.refusals for _, outcome in results)
    )


if __name__ == "__main__":
    _main()
