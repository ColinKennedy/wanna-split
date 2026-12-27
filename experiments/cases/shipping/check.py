"""Compare reviewed shipping rewrites with the original module."""

import itertools
import pathlib
import runpy
import sys


def _outcomes(path: pathlib.Path) -> tuple[object, ...]:
    """Exercise rounding, minimums, fallback rates and missing input fields."""
    quote = runpy.run_path(str(path))["shipping_quote"]
    carrier = {
        "zones": {"ABC": "local"},
        "rates": {"local": 4, "remote": 9},
        "packaging_grams": 100,
        "minimum": 6,
    }
    results = []
    for code, weight in itertools.product(
        ("a bc2", "xyz", None), (0, 450, 451, 950, 951)
    ):
        order = {
            "destination": {"postal_code": code},
            "items": ({"quantity": 2, "grams": weight},),
        }
        results.append(_result(quote, order, carrier))
    for order in (
        {},
        {"destination": {"postal_code": ""}, "items": ()},
        {"destination": {"postal_code": "abc"}},
        {"destination": {}, "items": ({},)},
    ):
        results.append(_result(quote, order, carrier))
    return tuple(results)


def _result(quote, order, carrier):
    """Keep exception types and arguments visible for comparison."""
    try:
        return quote(order, carrier)
    except (KeyError, AttributeError) as error:
        return type(error), error.args


def main(directory: pathlib.Path) -> None:
    """Run only after inspecting the generated Python files."""
    expected = _outcomes(pathlib.Path(__file__).with_name("source.py"))
    paths = sorted(directory.glob("*.py"))
    if not paths:
        raise SystemExit("No candidates found")
    for path in paths:
        if _outcomes(path) != expected:
            raise SystemExit(f"Different behavior in {path}")
        print(f"{path} passed {len(expected)} examples")


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]))
