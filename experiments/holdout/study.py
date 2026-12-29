"""Reproduce the frozen evaluation on the two samples, one stage at a time."""

import argparse
import ast
import hashlib
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import TypedDict, cast

from .rez import checks as rez
from .stdlib import checks as stdlib

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parents[1]
_LOCK = _HERE / "frozen.json"
_BIN = _ROOT / "target" / "debug"


class Frozen(TypedDict):
    """The settings and input hashes fixed before the comparison."""

    editor: str
    judge: str
    style: str
    rubric: str
    sha256_lf: dict[str, str]


def _read(path: Path) -> object:
    """Load one local experiment record."""
    return json.loads(path.read_bytes())


def _digest(path: Path) -> str:
    """Ignore platform newline conversion when checking frozen files."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _request_digest(out: Path) -> str:
    """Compare all 40 dry runs, ignoring shuffled assignments and line endings."""
    prompts = tuple(
        (
            case.name(),
            sorted(
                (key["condition"], key["prompt"].replace("\r\n", "\n"))
                for key in (
                    cast("dict[str, str]", _read(path))
                    for path in (out / "preview" / case.name() / "key").glob("1-?.json")
                )
            ),
        )
        for case in sample()
    )

    return hashlib.sha256(json.dumps(prompts).encode()).hexdigest()


def _check_frozen(frozen: Frozen, out: Path) -> None:
    """Require the settings, inputs and prompts that were frozen."""
    if _read(out / _LOCK.name) != frozen:
        raise ValueError("Run uses different settings")

    for relative, expected in frozen["sha256_lf"].items():
        # The original linter's hashes identify the version used. A newer
        # linter is acceptable only if every decision and prompt still match.
        if (
            not relative.startswith("rtb/src/")
            and _digest(_ROOT / relative) != expected
        ):
            raise ValueError(f"Frozen input changed: {relative}")

    if _request_digest(out) != (_HERE / "requests.sha256").read_text().strip():
        raise ValueError("The prompts differ from the frozen sample")


def verify_inputs(out: Path) -> Frozen:
    """Require the same prompts even when replaying with a later linter build."""
    frozen = cast("Frozen", _read(_LOCK))

    _check_frozen(frozen, out)

    return frozen


@dataclass(frozen=True)
class Case:
    """One independently selected function, including its source location."""

    cohort: str
    slug: str
    function: str
    origin: str

    def name(self) -> str:
        """Give each directory and viewer link a unique identifier."""
        return f"{self.cohort}-{self.slug}"

    def directory(self) -> Path:
        """Return the folder consumed by wanna-split-eval."""
        return _HERE / self.cohort / self.slug


def sample() -> tuple[Case, ...]:
    """Keep all cases in the original order, including abstentions."""
    return tuple(
        Case(cohort, **row)
        for cohort in ("rez", "stdlib")
        for row in json.loads((_HERE / cohort / "sample.json").read_bytes())
    )


def _signature(text: str, name: str) -> str:
    """Compare the callable interface without evaluating default expressions."""
    tree = ast.parse(text)

    if any(isinstance(node, (ast.Import, ast.ImportFrom)) for node in ast.walk(tree)):
        raise ValueError("Unexpected import")

    functions = tuple(
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == name
    )

    if len(functions) != 1:
        raise ValueError(f"Expected one definition of {name}")

    args = functions[0].args

    for node in ast.walk(args):
        if isinstance(node, ast.arg):
            node.annotation = None

    return ast.dump(args)


def _check_reviewed(case: Case, trial: Path) -> None:
    """Execute inspected Python only in this stage. Record both outcomes on failure."""
    original = (case.directory() / "source.py").read_text(encoding="utf8")

    if (trial / "source.py").read_text(encoding="utf8") != original:
        raise ValueError(f"Wrong input for {case.name()}")

    signature = _signature(original, case.function)
    checks = rez if case.cohort == "rez" else stdlib
    result: dict[str, dict[str, object]] = {}

    for key in ("1-1", "1-2"):
        path = trial / "review" / f"{key}.py"

        if not path.exists():
            result[key] = {"error": "No module returned"}

            continue

        text = path.read_text(encoding="utf8")
        record: dict[str, object] = {"sha256": _digest(path)}

        try:
            if _signature(text, case.function) != signature:
                raise ValueError(f"Changed parameter list for {case.function}")

            record["checks"] = checks._check(case.slug, text)
        except Exception as error:  # noqa: BLE001 - record one failed candidate and check its partner
            record["error"] = f"{type(error).__name__}: {error}"

        result[key] = record

    (trial / "checks.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(
        case.name(),
        tuple(item.get("error", item.get("checks")) for item in result.values()),
    )


def passed(trial: Path) -> bool:
    """Only the exact two reviewed, passing candidates may enter a comparison."""
    checks = cast("dict[str, dict[str, object]]", _read(trial / "checks.json"))

    if set(checks) != {"1-1", "1-2"}:
        raise ValueError("Missing behavior check")

    for key, result in checks.items():
        path = trial / "review" / f"{key}.py"

        if result.get("sha256") != (_digest(path) if path.exists() else None):
            raise ValueError(f"Candidate changed after review: {path}")

    return all(
        cast("int", row.get("checks", 0)) > 0 and "error" not in row for row in checks.values()
    )


def _edit(case: Case, out: Path, preview: bool) -> bool:
    """Ask the existing runner for exactly one plan in the default display."""
    target = (out / "preview" if preview else out) / case.name()
    command = (
        str(_BIN / "wanna-split-eval"),
        "--case",
        str(case.directory()),
        "--model",
        "haiku",
        "--styles",
        "review",
        "--maximum-plans",
        "1",
        "--out",
        str(target),
    )

    if preview:
        subprocess.run((*command, "--dry-run"), check=True, capture_output=True)

        return True

    return subprocess.run(command, check=False).returncode == 0


def _judge(trial: Path) -> bool:
    """Retry an incomplete judge response once, preserving the first attempt."""
    if not passed(trial):
        return False

    command = (
        str(_BIN / "judge"),
        str(trial),
        "--model",
        "sonnet",
        "--reverse",
        "--rubric",
        str(_ROOT / cast("Frozen", _read(_LOCK))["rubric"]),
    )

    for folder in ("judgments", "judgments-retry"):
        directory = trial / folder

        if (directory / "results.json").is_file():
            return True

        if (
            not directory.exists()
            and subprocess.run(
                (*command, "--output-name", folder), check=False
            ).returncode
            == 0
        ):
            return True

    return False


def _parse_options() -> argparse.Namespace:
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage", choices=("preview", "generate", "check-reviewed", "judge")
    )
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    options = parser.parse_args()

    return options


def _main() -> int:
    """Keep all code execution separate from editing and anonymous judging."""
    options = _parse_options()
    out = options.out.resolve()

    if options.stage != "check-reviewed":
        subprocess.run(
            ("cargo", "build", "--locked", "--workspace", "--bins"),
            cwd=_ROOT,
            check=True,
        )

    if options.stage in ("preview", "generate"):
        out.mkdir(parents=True)
        (out / _LOCK.name).write_bytes(_LOCK.read_bytes())

        for case in sample():
            _edit(case, out, preview=True)

    verify_inputs(out)
    eligible = tuple(
        case
        for case in sample()
        if (out / "preview" / case.name() / "key" / "1-2.json").is_file()
    )
    print(
        f"{len(eligible)} of {len(sample())} functions have recommendations.",
        flush=True,
    )

    if options.stage == "preview":
        return 0

    if options.stage == "check-reviewed":
        for case in eligible:
            _check_reviewed(case, out / case.name())

        return int(not all(passed(out / case.name()) for case in eligible))

    with ThreadPoolExecutor(max_workers=options.jobs) as workers:
        if options.stage == "generate":
            results = tuple(
                workers.map(lambda case: _edit(case, out, preview=False), eligible)
            )
        else:
            results = tuple(
                workers.map(_judge, (out / case.name() for case in eligible))
            )

    return int(not all(results))


if __name__ == "__main__":
    raise SystemExit(_main())
