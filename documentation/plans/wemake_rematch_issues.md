# Follow-ups from the wemake rematch

`wanna-split` has two separate questions to answer. Does the
linter find a useful boundary, and does an editor use that boundary well?
The current review covers detection. Further rewrites and grading are on hold.

- The local `experiments/results/wemake_rematch.md` contains the earlier
  rewrite scores, snippets, commands and scripts.
- [Helper recovery](../../experiments/results/colin-kennedy/rematch.md)
  compares the inlined helpers with the actual first plans.
- [Independent sample](../../experiments/results/colin-kennedy/detection.md)
  distinguishes missed splits, unnecessary suggestions and boundary quality.

## Where things stand

Scores are the share of other versions each one ranked above in blind AI
grading, after the rule against handing a whole job to one helper. wanna-split rewrites
come from commit `2a4c184`.

| Version | Score |
| --- | --- |
| wemake | 63% |
| wanna-split | 54% |
| "Revise this file", no tool | 54% |
| Original code | 36% |

wanna-split won 7 functions against wemake and lost 12. It did no better than asking for
a rewrite with no tool.

## Tool issues

### 1. Keep the summary decision together

- [x] [DuplicateRequires.run](../../experiments/results/colin-kennedy/index.html?set=rematch#duplicates)
  has recommendations at 14–15 and 18–22. The summary originally fell
  below the threshold because it hides only `beginning`. Each branch
  chooses that temporary. The calculation that follows produces one
  `summary` for two distinct consumers. The helper needs only `result`.
- wemake's rewrite made this `_make_summary`, and the user judged that rewrite
  better.
- The [regression tests](../../wanna-split/tests/choice.rs) also cover reassignment,
  a non-text calculation and a call between dependent statements.

### 2. Preserve the interleaved call

- [x] Keep lines 28 and 30–31 separate. The editor using wemake’s findings
  moved `base_checker.Code(...)` at 29 into the final return. That can
  change the first exception and run a lookup that used to be skipped.
  Data independence alone cannot justify moving that call. An acceptable
  helper must preserve the order of all calls and attribute reads.

### 3. Most inlined helpers are not found exactly

- [ ] At `d23b8d2`, wanna-split flags all 19 flattened functions and matches 22 of
  53 helper ranges in 15 functions. It also flags 6 of the 19 original
  callers. Review the four overlaps separately from new flags on originals.
- An exact match is a strict measure. A different range can still be a good
  split.

### 4. Largest gaps in rewrite quality

- [ ] Prioritize inspection of the actual boundaries. `bumpversion` now
  recovers the conditional edits, `shared` the full namespace setup and
  `plugins` both eager probes. Inspect the remaining context-sensitive
  installation work and the combined selection and traversal in `levels`.

| Function | wanna-split | wemake |
| --- | --- | --- |
| `pipinstall` | 28% | 90% |
| `bumpversion` | 22% | 69% |
| `shared` | 43% | 90% |
| `plugins` | 23% | 70% |
| `levels` | 35% | 78% |

These rest on AI grades, which have disagreed with the user (see below). Read
the code before acting on a number. In `plugins`, the user judged wanna-split's version
better.

### 5. Silence on `with` and `lambda` (fixed)

At `693ca0f`, wanna-split gave nothing on 11 of 19 functions. A single `with` block or
`lambda` was enough to silence it. At `2a4c184` and `39826b0` all 19 get at
least one suggestion.

## Evaluation issues

### 6. AI graders reward pushing work into helpers

- [ ] Get blind picks from a person on a set of pairs, then measure how often the
  graders agree.

| Function | User's pick | Graders' pick |
| --- | --- | --- |
| `_resolve_to_absolute` | wanna-split | wemake |
| `register_plugins` | wanna-split | wemake |
| `DuplicateRequires.run` | wemake | wemake |

The user knew which tool wrote each. They object to handing a whole job or loop
body to one helper, and to hiding list changes inside a helper. Adding a rule
against the first to the grading prompt moved wemake from 66% to 63% and wanna-split
from 56% to 54%.

### 7. Every test function has been used in development

- [x] Measure detection on 96 functions selected independently from 16
  other projects. Both readers agreed on a split for 39 and on leaving
  42 alone. wanna-split flags 9 of the former and 4 of the latter at `d23b8d2`.
- [ ] Use fresh functions for any future rewrite study. The 19 rematch
  pairs and previous source reviews are now development examples.

### 8. The rewrite prompt may not suit wanna-split

- [ ] wanna-split's text calls its ranges optional, but the benchmark told the AI
  "Resolve them", to match wemake. Compare against wording such as "revise this
  function for readability".

### 9. The latest planner has not been rewritten or graded

- [ ] Rerun at the current commit. Scores above are from `2a4c184`; the planner
  has changed since.

### 10. The benchmark is fragile

- [x] Preserve all 19 pairs, source hashes and frozen first plans in the
  [offline viewer](../../experiments/results/colin-kennedy/index.html?set=rematch).
  The original rewrite runs and grader artifacts remain local.
- [ ] The behavior checks were run with a Python environment in a temporary
  folder. The replacement commands in the report have not been tried.
- [ ] wemake and no-tool rewrites are reused, not regenerated.
- The tool has only three attempts per function, and snippets show only the
  first.

## Suggested order

Keep reviewing the detection failures in 3 and 4. When rewrite evaluation
resumes, calibrate the graders against blind human choices in 6 before
using scores to compare the wording and planner changes.
