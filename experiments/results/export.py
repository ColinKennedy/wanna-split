"""Rebuild the public comparison records from local, completed trials."""

import json
from collections import Counter
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent
RUNS = OUTPUT.parents[1] / "runs"
TRIALS = (
    "ship1",
    "alerts1",
    "booking1",
    "levels2",
    "archive2",
    "links2",
    "symlinks2",
    "levels3",
    "archive3",
    "links3",
    "symlinks3",
)


def _read(path: Path) -> str:
    """Keep the original text with portable line endings."""
    return path.read_text(encoding="utf8")


def _rewrite(run: Path, identifier: str, structure: dict[str, dict[str, object]], baseline: str) -> str:
    """Keep only the wanna-split suffix, resolved editor, code and reference measurements."""
    key = run / "key"
    (model,) = json.loads(_read(key / f"{identifier}.response.json"))["modelUsage"]
    prompt = json.loads(_read(key / f"{identifier}.json"))["prompt"]

    if not prompt.startswith(baseline):
        raise ValueError(f"{run.name} {identifier} uses a different baseline")

    guidance = prompt[len(baseline) :].strip()
    text = f"Editor `{model}`\n\n"

    if guidance:
        text += f"```text\n{guidance}\n```\n\n"

    if structure:
        match = structure[identifier]
        text += (
            f"Caller matches = {match['caller']}. "
            f"Matched {match['matched_helpers']} of {match['expected_helpers']} reference helpers "
            f"with {match['actual_helpers']} generated. "
            f"All groups match = {match['same_groups']}.\n\n"
        )

    code = _read(run / "review" / f"{identifier}.py")

    return text + f"```python\n{code}```\n\n"


def _judgment(path: Path, vote: str) -> str:
    """Preserve A and B assignments so each rationale can be read in context."""
    record = json.loads(_read(path))
    response = record["response"]
    (model,) = response["modelUsage"]
    result = json.loads(response["result"])
    order = ("guided", "unaided") if record["guided_first"] else ("unaided", "guided")
    winner = {"A": order[0], "B": order[1], "tie": "tie"}[result["winner"]]

    if winner != vote:
        raise ValueError(f"Inconsistent verdict in {path}")

    return (
        f"### A = {order[0]}, B = {order[1]}\n\n"
        f"Judge `{model}` chose **{winner}**.\n\n{result['reason']}\n\n"
        f"Risk reported by the judge — {result['risk']}\n\n"
    )


def _export(name: str) -> tuple[str, tuple[str, ...], tuple[str, ...]]:
    """Share each baseline across the trial's comparisons without copying raw logs."""
    run = RUNS / name
    case = "shipping" if name == "ship1" else name[:-1]
    source = _read(run / "source.py")
    judgments = run / "judgments"
    results = json.loads(_read(judgments / "results.json"))
    (base,) = {result["baseline"] for result in results}
    baseline = json.loads(_read(run / "key" / f"{base}.json"))["prompt"]
    instructions, separator, remainder = baseline.replace("\r\n", "\n").partition(
        source
    )

    if (
        not separator
        or remainder
        or source != _read(OUTPUT.parent / "cases" / case / "source.py")
    ):
        raise ValueError(f"Source mismatch in {name}")

    if _read(judgments / "rubric.md") != _read(OUTPUT.parent / "judge.md"):
        raise ValueError(f"Rubric mismatch in {name}")

    structure = json.loads(_read(run / "structure.json")) if name[-1] != "1" else {}
    text = f"# {case.capitalize()} · {name}\n\n[Source](../cases/{case}/source.py)"

    if structure:
        text += f" · [Reference](../cases/{case}/reference.py)"

    text += "\n\n## Unaided\n\n" + _rewrite(run, base, structure, baseline)

    for result in results:
        identifier = result["id"]
        text += f"## {result['condition']} · {result['outcome']}\n\n"
        text += _rewrite(run, identifier, structure, baseline)

        for index, vote in enumerate(result["votes"]):
            text += _judgment(judgments / f"{identifier}-{index}.json", vote)

    (OUTPUT / f"{name}.md").write_text(
        text.rstrip() + "\n", encoding="utf8", newline="\n"
    )
    rows = tuple(
        f"| [{name}]({name}.md) | {r['condition']} | {r['outcome']} |" for r in results
    )

    return instructions.strip(), rows, tuple(r["outcome"] for r in results)


def _main() -> None:
    """Regenerate the snapshot and report paired outcomes, counting each pair once."""
    exports = tuple(_export(name) for name in TRIALS)
    totals = Counter(outcome for _, _, outcomes in exports for outcome in outcomes)
    rows = "\n".join(row for _, table, _ in exports for row in table)
    synthetic, rez = dict.fromkeys(prompt for prompt, _, _ in exports)
    summary = f"""# Pilot comparisons under the original rubric

Across {totals.total()} pairs the [judge](../judge.md) preferred wanna-split guidance in both orders
{totals["guided"]} times and the unaided version {totals["unaided"]} times.
The two votes differed for {totals["disagreement"]} pairs.
Several comparisons share the same source or baseline.

| Run | Guidance | Verdict across both orders |
| --- | --- | --- |
{rows}

## Shared editing instructions

Runs ending in 1 use these instructions.

```text
{synthetic}
```

Runs ending in 2 or 3 use these instructions for the Rez excerpts.

```text
{rez}
```

The source follows the instructions. Guided requests append the wanna-split text
shown in each record. Each pair receives two independent judgments in
opposite orders. The [structural comparison](../structure.py) checks
which function owns each call and loop separately from readability.

Rebuild with `python experiments/results/export.py` using the original
local run directories. The exporter makes no model requests.
"""
    (OUTPUT / "pilot.md").write_text(summary, encoding="utf8", newline="\n")


if __name__ == "__main__":
    _main()
