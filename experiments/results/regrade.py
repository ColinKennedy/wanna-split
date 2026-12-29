"""Audit both blind votes per rewrite pair and compare two frozen rubrics offline."""

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import NotRequired, TypedDict, cast

# mypy checks only the flat imports, see [tool.mypy].
_IN_PACKAGE = bool(__package__)

if _IN_PACKAGE:
    from .export import OUTPUT, RUNS, TRIALS
else:
    from export import OUTPUT, RUNS, TRIALS

_EDITOR = "claude-haiku-5-5"
_JUDGE = "claude-sonnet-5-6"
_AXES = ("winner", "caller", "implementation")


class Response(TypedDict):
    """The part of a saved model reply that is audited."""

    modelUsage: dict[str, object]
    result: str
    is_error: NotRequired[bool]


class Saved(TypedDict):
    """One saved judgment, editor reply or condition key."""

    condition: str
    guided_first: bool
    prompt: str
    response: Response
    modelUsage: dict[str, object]


class Row(TypedDict):
    """The summary of one comparison."""

    id: str
    baseline: str
    condition: str
    votes: list[str]
    outcome: str
    caller_outcome: NotRequired[str]
    implementation_outcome: NotRequired[str]


class _Vote(TypedDict, total=False):
    guided_first: bool
    winner: str
    caller: str
    implementation: str
    reason: str
    risk: str
    caller_reason: str
    implementation_reason: str


@dataclass(frozen=True)
class _Pair:
    """One comparison. Both rubrics see the same source and the same two rewrites."""

    trial: str
    style: str
    original: tuple["_Vote", "_Vote"]
    revised: tuple["_Vote", "_Vote"]

    def votes(self, axis: str) -> tuple[str, str]:
        """Return choices in guided-first, unaided-first order."""
        first, second = self.original if axis == "original" else self.revised
        key = "winner" if axis == "original" else axis

        return (
            cast("dict[str, str]", first)[key],
            cast("dict[str, str]", second)[key],
        )


# Reading the file is the whole job, so the parameter has to be the path.
def read_exact_text(path: Path) -> str:  # colint: ignore[API-002]
    """Preserve exact line endings when reconstructing prompts."""
    return path.read_bytes().decode("utf8")


def load_record(path: Path) -> object:
    """Read a saved response or condition key."""
    return json.loads(read_exact_text(path))


def find_consensus(first: str, second: str) -> str:
    """A tie requires two explicit ties. A split decision stays unresolved."""
    return first if first == second else "disagreement"


def _vote(
    path: Path,
    row: "Row",
    rubric: str,
    original: str,
    guided: str,
    unaided: str,
    axes: tuple[str, ...],
) -> "_Vote":
    """Rebuild the exact prompt and decode the anonymous letters from this order."""
    record = cast(Saved, load_record(path))
    first = record["guided_first"]

    if not isinstance(first, bool) or record["condition"] != row["condition"]:
        raise ValueError(f"Bad presentation metadata in {path}")

    a, b = (guided, unaided) if first else (unaided, guided)

    if record["prompt"] != f"{rubric}\nOriginal\n{original}\nA\n{a}\nB\n{b}":
        raise ValueError(f"Source, rubric or candidate mismatch in {path}")

    response = record["response"]

    if tuple(response["modelUsage"]) != (_JUDGE,) or response.get("is_error"):
        raise ValueError(f"Unexpected judge response in {path}")

    detail = json.loads(
        response["result"].strip().removeprefix("```json").removesuffix("```")
    )
    labels = {
        "A": "guided" if first else "unaided",
        "B": "unaided" if first else "guided",
        "tie": "tie",
    }

    for axis in axes:
        if detail.get(axis) not in labels:
            raise ValueError(f"Missing or invalid {axis} in {path}")

    reasons = ("risk", "reason") + tuple(f"{axis}_reason" for axis in axes[1:])

    for key in reasons:
        if not isinstance(detail.get(key), str) or not detail[key].strip():
            raise ValueError(f"Missing {key} in {path}")

    vote: _Vote = {"guided_first": first}
    decoded = cast("dict[str, str]", vote)
    decoded.update((axis, labels[detail[axis]]) for axis in axes)
    decoded.update((key, detail[key]) for key in reasons)

    return vote


def read_votes(folder: Path, row: "Row", revised: bool) -> tuple["_Vote", "_Vote"]:
    """Validate both orders and the saved aggregate, then put guided-first first."""
    run = folder.parent
    rubric = read_exact_text(OUTPUT.parent / ("judge-v2.md" if revised else "judge.md"))

    if read_exact_text(folder / "rubric.md") != rubric:
        raise ValueError(f"Rubric changed in {folder}")

    source = read_exact_text(run / "source.py")
    guided, unaided = (
        read_exact_text(run / "review" / f"{name}.py") for name in (row["id"], row["baseline"])
    )
    votes = tuple(
        _vote(
            folder / f"{row['id']}-{index}.json",
            row,
            rubric,
            source,
            guided,
            unaided,
            _AXES if revised else ("winner",),
        )
        for index in range(2)
    )
    winners = [vote["winner"] for vote in votes]

    if (
        votes[0]["guided_first"] == votes[1]["guided_first"]
        or winners != row["votes"]
        or find_consensus(*winners) != row["outcome"]
    ):
        raise ValueError(f"Invalid orders or summary for {folder} {row['id']}")

    first, second = votes

    return (first, second) if first["guided_first"] else (second, first)


def _pairs(name: str) -> tuple[_Pair, ...]:
    """Require one complete pair per guided condition in the trial key."""
    run = RUNS / name
    keys = {
        p.stem: cast(Saved, load_record(p))["condition"]
        for p in (run / "key").glob("*.json")
        if "." not in p.stem
    }
    (base,) = (key for key, condition in keys.items() if condition == "unaided")

    for key in keys:
        response = cast(Saved, load_record(run / "key" / f"{key}.response.json"))

        if tuple(response["modelUsage"]) != (_EDITOR,):
            raise ValueError(f"Unexpected editor in {name} {key}")

    expected = sorted((key, base, value) for key, value in keys.items() if key != base)
    folders = (run / "judgments", run / "judgments-v2")
    summaries: tuple[list[Row], ...] = tuple(
        json.loads(read_exact_text(folder / "results.json")) for folder in folders
    )

    for rows in summaries:
        if sorted((r["id"], r["baseline"], r["condition"]) for r in rows) != expected:
            raise ValueError(f"Incomplete or mismatched trial {name}")

    revised = {r["id"]: r for r in summaries[1]}

    return tuple(
        _Pair(
            name,
            row["condition"],
            read_votes(folders[0], row, False),
            read_votes(folders[1], revised[row["id"]], True),
        )
        for row in summaries[0]
    )


def _cell(votes: tuple[str, str]) -> str:
    """Display both choices whenever the two orders disagree."""
    return votes[0] if votes[0] == votes[1] else " · ".join(votes)


def _summary(pairs: tuple[_Pair, ...], label: str, axis: str) -> str:
    """Count each comparison once, regardless of how many judgments it has."""
    totals = Counter(find_consensus(*p.votes(axis)) for p in pairs)

    return f"| {label} | {totals['guided']} | {totals['unaided']} | {totals['tie']} | {totals['disagreement']} |"


def _row(pair: _Pair) -> str:
    """Link each comparison to both its saved rewrites and the input code."""
    case = "shipping" if pair.trial == "ship1" else pair.trial[:-1]
    cells = " | ".join(_cell(pair.votes(axis)) for axis in ("original", *_AXES))

    return f"| [{pair.trial}]({pair.trial}.md) · [source](../cases/{case}/source.py) | {pair.style} | {cells} |"


def _report(pairs: tuple[_Pair, ...]) -> str:
    """Summarize the two reading tasks without collapsing conflicting judgments."""
    changes = Counter(
        (find_consensus(*pair.votes("original")), find_consensus(*pair.votes("winner")))
        for pair in pairs
    )
    changed = tuple(
        f"{count} from {before} to {after}"
        for (before, after), count in sorted(changes.items())
        if before != after
    )
    lines = [
        "# Regrading the same 16 rewrite pairs",
        f"Both the [original rubric](../judge.md) and the [revised rubric](../judge-v2.md) use `{_JUDGE}` to compare the same `{_EDITOR}` rewrites. Only the rubric changes for a given pair and presentation order. Each pair has two votes per rubric, one in each order.",
        "The revised rubric prioritizes a clearly better caller. When the callers are equally clear, ease of changing a rule decides the winner. A tie requires two tie votes. Disagreement includes split preferences and any preference paired with a tie.",
        "## Results by task",
        "| Task | Guided | Unaided | Tie | Disagreement |\n| --- | ---: | ---: | ---: | ---: |\n"
        + "\n".join(
            _summary(pairs, label, axis)
            for label, axis in (
                ("Original overall", "original"),
                ("Revised overall", "winner"),
                ("Following the caller", "caller"),
                ("Changing a rule", "implementation"),
            )
        ),
        "Changes in the overall result include " + ", ".join(changed) + "."
        if changed
        else "All overall results stayed the same.",
        "Several pairs share the same source or baseline. These are repeated measurements on seven functions. A change in verdict can also reflect variability in the judge.",
        "The first revised response for [archive2](archive2.md) omitted the required overall winner. The comparison excludes that incomplete response and uses both orders from a retry with unchanged settings.",
        "## Results by pair",
        "Guided means the editor received wanna-split output. Two labels in a cell show the vote with the guided rewrite first, then the vote with it second.",
    ]

    for title, suffix in (
        ("Synthetic functions", "1"),
        ("Inlined Rez functions", ("2", "3")),
    ):
        subset = tuple(pair for pair in pairs if pair.trial.endswith(suffix))
        lines.extend(
            (
                f"### {title}",
                "| Rewrites and input | wanna-split style | Original | Revised | Caller | Implementation |\n| --- | --- | --- | --- | --- | --- |\n"
                + "\n".join(_row(pair) for pair in subset),
            )
        )

    links = next(pair for pair in pairs if pair.trial == "links3")
    lines.extend(
        (
            "## The documentation link lookup",
            "The [original votes](links3.md) both preferred the unaided version, which separates dependency resolution from documentation lookup. The revised judge weighs the cost of passing `dependencies` through the caller against the effort of finding the lookup rule. Its explanations follow in each presentation order.",
        )
    )

    for order, detail in zip(
        ("A guided, B unaided", "A unaided, B guided"), links.revised, strict=True
    ):
        lines.extend(
            (
                f"### {order}",
                f"**Caller · {detail['caller']}**  \n{detail['caller_reason']}",
                f"**Implementation · {detail['implementation']}**  \n{detail['implementation_reason']}",
                f"**Overall · {detail['winner']}**  \n{detail['reason']}",
            )
        )

    lines.append(
        "The [nested lookup experiment](nested-links.md) keeps the intermediate set in the private helper and tests whether the editor follows that layout. Its votes are separate from these 16 pairs."
    )
    lines.append(
        "Regenerate with `python -B experiments/results/regrade.py` from the workspace root. The exporter verifies the saved prompts, rubrics, model IDs and votes in the local run directories without calling a model."
    )

    return "\n\n".join(lines) + "\n"


if __name__ == "__main__":
    comparisons = tuple(pair for trial in TRIALS for pair in _pairs(trial))

    if len(comparisons) != 16:
        raise ValueError("Expected 16 pairs")

    (OUTPUT / "regrade.md").write_text(
        _report(comparisons), encoding="utf8", newline="\n"
    )
