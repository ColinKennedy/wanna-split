"""Compare the ownership of recognizable operations without matching helper names."""

import ast
import json
import pathlib
import sys
from collections import Counter
from typing import cast

from inline import ROOT


def _groups(path: pathlib.Path, entry: str) -> dict[str, tuple[str, ...]]:
    """Group stable external call targets by their enclosing function."""
    functions = tuple(
        node
        for node in ast.parse(path.read_text(encoding="utf8")).body
        if isinstance(node, ast.FunctionDef)
    )
    names = {function.name for function in functions}

    if entry not in names:
        raise ValueError(f"Missing {entry} in {path}")

    groups = {}

    for function in functions:
        calls = []

        for node in ast.walk(function):
            if isinstance(node, (ast.For, ast.While)):
                calls.append(type(node).__name__)

            if not isinstance(node, ast.Call):
                continue

            target = ast.unparse(node.func)

            if target in names:
                continue

            if isinstance(node.func, ast.Attribute):
                # Collection names often change. Keep method names stable.
                target = node.func.attr

            calls.append(target)

        groups[function.name] = tuple(sorted(calls))

    return groups


def _compare(reference: pathlib.Path, candidate: pathlib.Path) -> dict[str, object]:
    """Match call and loop multisets one-to-one, keeping the entry point distinct."""
    first = ast.parse(reference.read_text(encoding="utf8")).body[0]
    entry = cast("ast.FunctionDef", first).name
    expected = _groups(reference, entry)
    actual = _groups(candidate, entry)
    caller = actual.pop(entry) == expected.pop(entry)
    matches = Counter(expected.values()) & Counter(actual.values())

    return {
        "caller": caller,
        "matched_helpers": sum(matches.values()),
        "expected_helpers": len(expected),
        "actual_helpers": len(actual),
        "same_groups": caller and matches.total() == len(expected) == len(actual),
    }


def main(case: str, run: pathlib.Path) -> None:
    """Save structural results separately from the blind vote."""
    results = {
        path.stem: _compare(ROOT / case / "reference.py", path)
        for path in sorted((run / "review").glob("*.py"))
    }
    report = json.dumps(results, indent=2)
    (run / "structure.json").write_text(report, encoding="utf8")
    print(report)


if __name__ == "__main__":
    main(sys.argv[1], pathlib.Path(sys.argv[2]))
