"""Run the paired readability experiment on inlined Rez callers in two stages."""

import argparse
import pathlib
import subprocess
import sys

import check_rez
import structure
from inline import CASES, ROOT, inline


def _generate(options: argparse.Namespace, case: str, run: pathlib.Path) -> None:
    """Regenerate the inlined source in an isolated folder without helper names."""
    source, _ = inline((ROOT / case / "reference.py").read_text(encoding="utf8"))
    check_rez.check(case)

    if source != (ROOT / case / "source.py").read_text(encoding="utf8"):
        raise ValueError(f"Stale {case} fixture. Run the recovery tests first.")

    folder = options.out / "inputs" / case
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "source.py").write_text(source, encoding="utf8", newline="\n")
    command = (
        "cargo",
        "run",
        "-q",
        "-p",
        "wanna-split-eval",
        "--",
        "--model",
        options.model,
        "--case",
        str(folder),
        "--out",
        str(run),
        "--styles",
        options.styles,
        "--repeat",
        str(options.repeat),
        "--maximum-plans",
        str(options.maximum_plans),
    )
    subprocess.run((*command, *(("--dry-run",) if options.dry_run else ())), check=True)


def _judge(options: argparse.Namespace, case: str, run: pathlib.Path) -> None:
    """Only run on trusted candidates. Check behavior before asking for a vote."""
    check_rez.check(case, run)
    command = (
        "cargo",
        "run",
        "-q",
        "-p",
        "wanna-split-eval",
        "--bin",
        "judge",
        "--",
        str(run),
        "--model",
        options.model,
        "--reverse",
        "--rubric",
        str(options.rubric),
    )
    subprocess.run(command, check=True)
    structure.main(case, run)


def _build_parser() -> argparse.ArgumentParser:
    """Describe the two actions and their options."""
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    generate = actions.add_parser(
        "generate", help="Inline and request independent rewrites"
    )
    generate.add_argument("--styles", default="review,outline")
    generate.add_argument("--repeat", type=int, default=1)
    generate.add_argument("--maximum-plans", type=int, default=1)
    generate.add_argument("--dry-run", action="store_true")
    judge = actions.add_parser(
        "judge-reviewed", help="Execute inspected candidates and judge passing pairs"
    )
    judge.add_argument(
        "--rubric", type=pathlib.Path, default=ROOT.parent / "judge-v2.md"
    )

    for action in (generate, judge):
        action.add_argument("--model", required=True)
        action.add_argument("--out", required=True, type=pathlib.Path)
        action.add_argument("--case", action="append", choices=CASES)

    return parser


def _run_each(options: argparse.Namespace) -> bool:
    """Continue after a failed case and remember that it failed."""
    failed = False

    for case in options.case or CASES:
        try:
            operation = _generate if options.action == "generate" else _judge
            operation(options, case, options.out / case)
        except (
            OSError,
            ValueError,
            AssertionError,
            subprocess.CalledProcessError,
        ) as error:
            print(f"{case} failed: {error}", file=sys.stderr)
            failed = True

    return failed


def _run_cases(parser: argparse.ArgumentParser) -> bool:
    """Run each chosen case and report whether any failed."""
    options = parser.parse_args()
    failed = _run_each(options)

    return failed


def _main() -> int:
    """Continue independent cases on failure and return a failing status."""
    parser = _build_parser()

    failed = _run_cases(parser)

    return int(failed)


if __name__ == "__main__":
    sys.exit(_main())
