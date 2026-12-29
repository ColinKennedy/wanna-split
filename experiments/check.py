"""Compare reviewed alert and booking rewrites with their original behavior."""

import copy
import itertools
import pathlib
import runpy
import sys
from collections.abc import Iterator
from typing import Protocol


class _Function(Protocol):
    def __call__(self, *args: object) -> object: ...


def _alerts() -> Iterator[tuple[dict[str, object], dict[str, object]]]:
    """Check missing routes, filtering before deduplication and batch boundaries."""
    events = tuple(
        {"id": key, "level": level, "title": f"  {key} {level}  "}
        for key, level in (("x", 1), ("x", 3), ("x", 4), ("y", 2), ("z", 5))
    )

    for target, threshold, limit in itertools.product(
        (" NEWS ", "general", "unknown"), (1, 2, 5, 6), (0, 1, 2, 3)
    ):
        yield (
            {"target": target, "events": events},
            {
                "aliases": {"news": "general"},
                "destinations": {"general": "office"},
                "threshold": threshold,
                "limit": limit,
            },
        )


def _booking() -> Iterator[
    tuple[dict[str, object], tuple[dict[str, object], ...]]
]:
    """Exercise competing validation errors, touching bookings and capacity ties."""
    rooms = (
        {"name": "C", "capacity": 4, "occupied": ()},
        {"name": "B", "capacity": 2, "occupied": ((500, 540), (585, 600))},
        {"name": "A", "capacity": 2, "occupied": ((590, 615),)},
    )

    for member, minutes, guests, start in itertools.product(
        ("", "J"), (0, 30, 60), (0, 2, 3, 5), ("bad", "8:30", "9:00", "9:30")
    ):
        yield (
            {
                "member": member,
                "minutes": minutes,
                "guests": guests,
                "start": start,
            },
            rooms,
        )


def _delivery_cases() -> Iterator[tuple[tuple[object, ...], int | None]]:
    """Check lazy limit lookup and delivery of two full batches plus a tail."""
    config = {
        "aliases": {},
        "destinations": {"news": "office"},
        "threshold": 2,
    }
    events = tuple(
        {"id": key, "level": 2, "title": f"  {key.upper()}  "} for key in "abcde"
    )
    batch = {"target": "news", "events": events}

    yield (dict(batch, events=()), config), None

    yield (batch, dict(config, threshold=3)), None

    yield (batch, config), None

    yield (batch, dict(config, limit=2)), None

    yield (batch, dict(config, limit=2)), 2


def _scenarios(case: str) -> Iterator[tuple[tuple[object, ...], int | None]]:
    """Run the pilot scenarios first, including failure on the first callback."""
    cases = {"alerts": _alerts, "booking": _booking}[case]

    for args in cases():
        yield args, None

        yield args, 1

    if case == "alerts":
        yield from _delivery_cases()


def _outcome(
    function: "_Function",
    arguments: tuple[object, ...],
    fail_at: int | None,
) -> tuple[object, ...]:
    """Include the failing call and any subsequent calls in the ordered trace."""
    calls: list[tuple[object, ...]] = []

    def record(*values: object) -> None:
        calls.append(values)

        if len(calls) == fail_at:
            raise RuntimeError("callback failed")

    try:
        result = function(*copy.deepcopy(arguments), record)
    except (ValueError, KeyError, RuntimeError) as error:
        return type(error), error.args, tuple(calls)

    return type(result), result, tuple(calls)


def _find_candidates(run: pathlib.Path) -> list[pathlib.Path]:
    """List the reviewed candidates and require at least one."""
    paths = sorted((run / "review").glob("*.py"))

    if not paths:
        raise SystemExit("No candidates")

    return paths


def _main(run: pathlib.Path, case: str) -> None:
    """Run only on inspected Python modules in a trusted directory."""
    name = {"alerts": "send_alerts", "booking": "reserve"}[case]
    source = pathlib.Path(__file__).parent / "cases" / case / "source.py"

    if source.read_bytes() != (run / "source.py").read_bytes():
        raise SystemExit("The fixture changed since generation")

    original = runpy.run_path(str(source))[name]
    paths = _find_candidates(run)

    for path in paths:
        candidate = runpy.run_path(str(path))[name]
        count = 0

        for args, fail_at in _scenarios(case):
            expected = _outcome(original, args, fail_at)
            actual = _outcome(candidate, args, fail_at)

            if expected != actual:
                raise SystemExit(
                    f"Mismatch in {path} for {args}, {fail_at=}. "
                    f"Expected {expected!r}, got {actual!r}"
                )

            count += 1

        print(f"{path} passed {count} examples")


if __name__ == "__main__":
    _main(pathlib.Path(sys.argv[1]), sys.argv[2])
