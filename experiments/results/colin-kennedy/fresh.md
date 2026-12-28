# Reviewing unfamiliar Python functions

[Batch 2 changes](index.html?set=second&review=updates) ·
[Review decisions](feedback.md#batch-2-decisions) ·
[Fresh 48](index.html?set=fresh) · [New splits](index.html?set=changes)

## Batch 2 after review

The first run flagged 21 of 66 functions. The revised planner flags 42.
Of the 25 first plans that changed, 22 are new, two add operations to an
accepted plan and one withdraws a recommendation. The 18 other first
plans and 23 **Leave alone** cases stay unchanged. The filter
[No recommendations on first run](index.html?set=second&review=quiet)
always shows those original 45 cases. The recommendation radio buttons
filter by the current analysis.

| Inspect | What changed |
| --- | --- |
| [Pair positioning](index.html?set=second#0074cd/caller) | The initial fill and the padded pass have their own calls. The list remains attached before the first append and the count stays between calls. |
| [Version handling](index.html?set=second#0beea9/caller) | The whole bump branch moves, including reporting and the dry-run decision. Saving remains an optional inner operation. |
| [Graph weights](index.html?set=second#049a09/caller) | Both graphs can use the same helper. Each edge update stays with its own cache clear. |
| [Project configuration](index.html?set=second#18ac49/caller) | Metadata and packaging precede the existing build-system step. |
| [Template diagnostics](index.html?set=second#11f63b) | wanna-split withdraws a helper that would leave only the final join and log in the caller. |

The [regressions](../../test_gallery_refresh.py) compare actual CLI plans
with the reviewed boundaries and the unchanged controls. They track how
well the analyzer fits this feedback. They cannot establish a readability
gain on unseen functions. The caller names are examples for the viewer.
The ranges and interfaces under **Current wanna-split** come from the executable.

## Reading the first-run evidence

Each independent sample contains two functions per project in each of
three size bands. Two Codex readers evaluated each original before seeing
any recommendations. A separate reader assessed proposed boundaries.
The table counts only examples selected before running wanna-split. An exact
match requires both readers and wanna-split to identify the same range.

| Independent sample | Functions | Both readers would split | wanna-split flagged among those | Both would leave alone | wanna-split flagged among those | Exact matches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Click, HTTPX, Packaging, Rich, pytest, PyYAML | 36 | 14 | 3 | 17 | 0 | 0 |
| Requests, Flask, Pydantic, NetworkX, Poetry, attrs, SQLAlchemy, fontTools | 48 | 25 | 4 | 13 | 0 | 2 |

In the first sample four pairs preferred another change and one pair
disagreed. wanna-split flagged one of those five. In the second sample seven
pairs preferred another change and three disagreed. All ten had no plan.
The two exact matches in that sample are the
[decimal pattern](index.html?set=second#083891/study) and the
[build-system section](index.html?set=second#18ac49/study).

### Additional cases

- The first six packages contain 1,053 eligible functions. wanna-split flagged
  134. Adding twelve flagged examples to the 36 produced the Fresh 48
  gallery. Across its 16 initial recommendations the third reader would
  use seven, revise three and skip six.
- The first full-file comparison adds Django, Sphinx, scikit-learn and
  pandas. Across 2,062 files and 31,380 definitions the number flagged
  rose from 1,587 to 1,592 between `f6a482c` and `7906aed`. The
  **New splits** gallery pairs these five changes with five controls.
  Both readers wanted a split in four of the five changes. They agreed
  on the exact range in one. The third reader accepted all five.
- The eight Batch 2 packages contain 4,400 eligible functions. wanna-split
  flagged 687 on the first run. For the four recommendations among the
  48 independent examples, the third reader would use three and revise
  one. Adding sixteen flagged examples gave another six to use, four
  to revise and six to skip.
- The final two Batch 2 examples are the only changes between `7906aed`
  and the original Batch 2 build across 1,196 files and 22,337 definitions.
  One [NetworkX finding](index.html?set=second#509382) appeared and one
  [SQLAlchemy finding](index.html?set=second#3a9e53) disappeared.
  Both builds flagged 1,052 definitions. These two cases bring the
  gallery to 66.

The selected additions make it easy to inspect successes and false
positives. Including them in a rate for the independent sample would
inflate the apparent frequency of recommendations.

## Reproducing a scan

Use Python 3.12 or newer. The [sampler](../../fresh_sample.py) pins each
repository, package directory and commit. It reads production files as
text and excludes test, vendor, example and fixture directories. Each
gallery entry links to the original lines and distribution notices.

```powershell
cargo build --release --locked -p wanna-split
python -B experiments/fresh_sample.py --fetch --batch second --binary target/release/wanna-split.exe
python -B experiments/results/colin-kennedy/refresh.py --check
```

Omit `--fetch` once the snapshots are present. Use `--batch first` for
the earlier projects. The sampler writes the population and the independent
selection before it analyzes any files. It ranks each location with a
fixed seed and selects body lengths of 12–19, 20–34 and 35–60 lines.
Blank lines, comment-only lines and docstrings do not count. Only
synchronous functions outside other functions spanning at most 120
source lines qualify.

To compare two executables over every definition, including nested and
async functions, supply `--survey --previous PATH` alongside `--binary`.
The survey records both binary digests, counts and first-plan differences
in `survey/summary.json` and `survey/changes.json` under
`runs/fresh-python/` or `runs/fresh-python/second/`. A new scan leaves
the gallery's saved first-run plans and reader decisions intact.
