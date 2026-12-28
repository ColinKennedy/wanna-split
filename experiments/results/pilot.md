# Pilot comparisons under the original rubric

Across 16 pairs the [judge](../judge.md) preferred wanna-split guidance in both orders
4 times and the unaided version 10 times.
The two votes differed for 2 pairs.
Several comparisons share the same source or baseline.

| Run | Guidance | Verdict across both orders |
| --- | --- | --- |
| [ship1](ship1.md) | Ranges | unaided |
| [ship1](ship1.md) | Deep | unaided |
| [ship1](ship1.md) | Caller | disagreement |
| [alerts1](alerts1.md) | Deep | unaided |
| [alerts1](alerts1.md) | Caller | unaided |
| [alerts1](alerts1.md) | Ranges | unaided |
| [booking1](booking1.md) | Caller | unaided |
| [booking1](booking1.md) | Ranges | guided |
| [levels2](levels2.md) | Review | disagreement |
| [archive2](archive2.md) | Review | guided |
| [links2](links2.md) | Review | unaided |
| [symlinks2](symlinks2.md) | Review | guided |
| [levels3](levels3.md) | Outline | guided |
| [archive3](archive3.md) | Outline | unaided |
| [links3](links3.md) | Outline | unaided |
| [symlinks3](symlinks3.md) | Outline | unaided |

## Shared editing instructions

Runs ending in 1 use these instructions.

```text
revise this function for readability

Return only the complete Python module without Markdown. Preserve behavior, evaluation order and public API.
```

Runs ending in 2 or 3 use these instructions for the Rez excerpts.

```text
revise this function for readability

Return only the complete Python module without Markdown. Preserve behavior, evaluation order and public API. Assume existing globals are provided. Do not add imports.
```

The source follows the instructions. Guided requests append the wanna-split text
shown in each record. Each pair receives two independent judgments in
opposite orders. The [structural comparison](../structure.py) checks
which function owns each call and loop separately from readability.

Rebuild with `python experiments/results/export.py` using the original
local run directories. The exporter makes no model requests.
