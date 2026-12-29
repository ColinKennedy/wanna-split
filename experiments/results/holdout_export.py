"""Audit the exact blind comparisons and publish code without session metadata."""

import argparse
import json
from pathlib import Path
from typing import cast

from ..holdout.study import Case, Frozen, passed, sample, verify_inputs
from .regrade import (
    Response,
    Row,
    Saved,
    find_consensus,
    load_record,
    read_exact_text,
    read_votes,
)


def _requests(folder: Path) -> dict[str, str]:
    """Pair requests by condition because the order is shuffled for each run."""
    keys = tuple(
        cast(Saved, load_record(key)) for key in (folder / "key").glob("1-?.json")
    )
    result = {key["condition"]: key["prompt"] for key in keys}

    if len(result) != len(keys):
        raise ValueError(f"Duplicate request in {folder}")

    return result


def _candidate(trial: Path, key: str, editor: str) -> str:
    """Verify that the review copy comes directly from a successful editor reply."""
    reply = cast(Response, load_record(trial / "key" / f"{key}.response.json"))

    if tuple(reply["modelUsage"]) != (editor,) or reply.get("is_error"):
        raise ValueError(f"Unexpected editor response in {trial}")

    answer = reply["result"].strip()

    if answer.startswith("```"):
        answer = answer.partition("\n")[2].removesuffix("```").strip()

    candidate = read_exact_text(trial / "review" / f"{key}.py")

    if candidate != answer + "\n":
        raise ValueError(f"Edited candidate in {trial} {key}")

    return candidate


def _verdict(trial: Path, ids: dict[str, str]) -> dict[str, object]:
    """Reconstruct both prompts and recompute all three outcomes from raw votes."""
    folder = trial / "judgments"

    if (trial / "judgments-retry").exists():
        if (folder / "results.json").exists():
            raise ValueError(f"Unexpected retry in {trial}")

        folder = trial / "judgments-retry"

    (row,) = cast("list[Row]", load_record(folder / "results.json"))

    if row["id"] != ids["guided"] or row["baseline"] != ids["unaided"]:
        raise ValueError(f"Wrong attribution for {trial}")

    votes = read_votes(folder, row, True)
    result: dict[str, object] = {"votes": votes}
    outcomes = cast("dict[str, str]", row)

    for field, key in (
        ("winner", "outcome"),
        ("caller", "caller_outcome"),
        ("implementation", "implementation_outcome"),
    ):
        outcome = find_consensus(*(cast("dict[str, str]", vote)[field] for vote in votes))

        if outcome != outcomes[key]:
            raise ValueError(f"Inconsistent {field} votes in {trial}")

        result[key] = outcome

    return result


def _export_case(out: Path, case: Case, frozen: "Frozen") -> dict[str, object]:
    """Account for every sampled function even when there is no grade."""
    preview = out / "preview" / case.name()
    trial = out / case.name()
    source = read_exact_text(preview / "source.py")

    if source.splitlines() != read_exact_text(case.directory() / "source.py").splitlines():
        raise ValueError(f"Preview source mismatch in {preview}")

    data: dict[str, object] = {
        "slug": case.name(),
        "origin": case.origin,
        "function": case.function,
        "source": source,
        "note": "",
    }
    requests = _requests(preview)
    baseline = requests["unaided"]

    if not baseline.startswith(
        "revise this function for readability\n\n"
    ) or not baseline.endswith(source):
        raise ValueError(f"Baseline mismatch in {preview}")

    if len(requests) == 1:
        if trial.exists():
            raise ValueError(f"Unexpected run after abstention in {preview}")

        return dict(data, status="abstained", note="wanna-split suggested no split.")

    guided = requests[frozen["style"]]
    prefixes = (baseline + "\nwanna-split:", baseline + "\nRTB:")

    if not guided.startswith(prefixes) or len(requests) != 2:
        raise ValueError(f"Guidance mismatch in {preview}")

    if _requests(trial) != requests or read_exact_text(trial / "source.py") != source:
        raise ValueError(f"Edited prompt or input in {trial}")

    data["guidance"] = guided[len(baseline) + 1 :]
    ids = {
        (
            "unaided"
            if cast(Saved, load_record(trial / "key" / f"{key}.json"))["condition"]
            == "unaided"
            else "guided"
        ): key
        for key in ("1-1", "1-2")
    }
    checks = cast("dict[str, dict[str, object]]", load_record(trial / "checks.json"))

    for arm, key in ids.items():
        if (trial / "review" / f"{key}.py").exists():
            data[arm] = _candidate(trial, key, frozen["editor"])

    if not passed(trial):
        errors = [
            f"{arm} {checks[key]['error']}"
            for arm, key in ids.items()
            if "error" in checks[key]
        ]

        return dict(data, status="failed", note=". ".join(errors))

    (count,) = {item["checks"] for item in checks.values()}

    return dict(data, status="scored", checks=count, **_verdict(trial, ids))


def _parse_arguments() -> argparse.Namespace:
    """Read the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).with_name("holdout.json")
    )
    args = parser.parse_args()

    return args


def _main() -> None:
    """Use the private logs offline. Do not execute candidates or contact a model."""
    args = _parse_arguments()
    frozen = verify_inputs(args.run)
    records = tuple(_export_case(args.run, case, frozen) for case in sample())
    settings = cast("dict[str, object]", frozen)
    public = {key: settings[key] for key in ("editor", "judge", "style")}
    public["cases"] = records
    args.output.write_text(
        json.dumps(public, indent=2, ensure_ascii=False) + "\n",
        encoding="utf8",
        newline="\n",
    )

    for row in records:
        if row["status"] != "abstained":
            print(
                row["slug"],
                row.get("outcome", row["status"]),
                row.get("caller_outcome", ""),
                row.get("implementation_outcome", ""),
            )


if __name__ == "__main__":
    _main()
