# Does wanna-split know when to split?

[Start with eight examples](index.html?set=third) ·
[Independent sample](index.html?set=third&review=primary) ·
[Possible misses](index.html?set=third&review=missed) ·
[Possible false alarms](index.html?set=third&review=excess)

The main problem is missed opportunities. In the independent sample both
readers wanted to split 39 functions. wanna-split at `d23b8d2` flagged 9 of those.
It left 38 of the 42 functions that both readers considered clear alone.
The earliest build found one more split and flagged one more clear
function. The sample shows little improvement from the earlier rounds
of feedback.

## How to read the comparison

The 96 functions come from 16 new projects. Each supplies two functions
with 12–19, two with 20–34 and two with 35–60 body lines. Blank lines,
comments and docstrings do not contribute to size. The reviewers see
the original comments. The [sampler](../../fresh_sample.py) excludes
nested and asynchronous functions and limits a definition to 120 source
lines. It ranks by a fixed hash of the pinned project, path, name and
line before running wanna-split. This gives every project and length range equal
weight. A random function from the full population may have different odds.

Two Codex reviewers independently read the
[originals](read-originals.md) without wanna-split's output. Each could choose a
split, leave the function alone, prefer another edit or withhold judgment.
They preferred another edit on seven, disagreed on eight and agreed on
one of the two main decisions on 81.

| First recommendation | Found a split | Missed a split | Flagged clear code | Left clear code alone |
| --- | ---: | ---: | ---: | ---: |
| Before the original gallery feedback | 10 | 29 | 5 | 37 |
| Batch 3 first run, `693ca0f` | 10 | 29 | 4 | 38 |
| After the inlined examples, `d23b8d2` | 9 | 30 | 4 | 38 |

**Results & method** in the viewer recalculates the current row from the
embedded CLI plans. The decision measure accepts any first recommendation
for a function the readers want split. This can overstate success. For
[template locals](index.html?set=third#12fe52) both readers wanted
147–163 while wanna-split moved 138–170. On
[shifted token entries](index.html?set=third#058b6b) all three selected
555–570. A third, independent reviewer assessed
[the exact boundaries](read-boundaries.md) with build labels hidden.
Of the 16 first plans on the independent sample, that reader would keep
nine, revise three and decline four.

The source readers also saw 24 undisclosed examples from the user's
Batch 2 decisions, balanced between split and leave alone. They agreed
on one of those decisions in 17 cases and matched the user's decision in
15. These checks are separate from all new examples. The reviewers use
the same model family and can share blind spots.

## What changed over time?

The frozen builds flagged the following numbers of the same 3,910 eligible
functions. The counts describe how often the tool speaks. Only the reviewed
sample supports conclusions about the quality of its decisions.

| Build | All eligible | Independent 96 |
| --- | ---: | ---: |
| Before the first gallery feedback | 584 | 17 |
| After the original gallery | 534 | 16 |
| After Fresh 48 | 535 | 16 |
| After Batch 2 | 538 | 16 |
| After the inlined examples | 574 | 15 |

The gallery includes 32 additional recommendations, two per project, and
106 additional comparisons. This covers all 111
[changed first plans](index.html?set=third&review=history), including
five already selected. Of those, 63 recommendations disappeared, 17
appeared, 30 changed top-level ranges and one changed only an optional
nested step. Of the 80 decisions to start or stop flagging, 42 moved
towards the two readers' shared preference and 25 moved away. The other
13 lack a shared split or leave-alone judgment. Only
[four first plans](index.html?set=third&review=recent) changed after the
original gallery round. The historical groups stay fixed when the CLI
changes.

## Did the inlining fixes help on other code?

On the same 96 functions, just [one decision](index.html?set=third&review=primary#079b39/study)
changed. Both readers wanted a helper to build an RDF bag. The old plan
only extracted the document lookup and missing-document check, which the
boundary reviewer rejected. Dropping that weak suggestion costs one hit
under the yes/no measure. wanna-split still misses the larger operation. There
is no demonstrated improvement in recall on the independent sample.

Across all 3,910 eligible functions, `d23b8d2` added a first plan for
48, withdrew 12 and changed 7 existing first plans relative to
`693ca0f`. The [67 affected functions](rematch-detection.json) include
source links, both first plans and the available reviews.

Two readers assessed the 47 additions present in an intermediate build
without seeing wanna-split's output. We mixed in 25 other examples. The first
plans for all 47 are identical in the final comparison. Both readers
wanted a split in 32, both preferred leaving 8 alone and the other 7
had mixed decisions or a preference for another edit. An independent
boundary reviewer would use 29 plans, revise 11 and skip 7. The last
addition, SQLFluff's `invoke_assert_code`, was outside this review.
This group was selected because wanna-split began flagging the function. It
cannot establish how many opportunities the tool still misses.

## Reproduce the sample

Use Python 3.12 or newer from the repository root. Omit `--fetch` when
the pinned sources are already cached. The command only parses Python.
It saves the full population, sample and output to
`runs/fresh-python/third/`. The results in the gallery stay frozen.

```powershell
cargo build --release --locked -p wanna-split
python -B experiments/fresh_sample.py --batch third --fetch --binary target/release/wanna-split.exe
python -B experiments/results/colin-kennedy/refresh.py --check
```

Pass `--previous` with a second executable to compare the same population.
Each source link uses a pinned revision. **Sources & notices** lists the
project notices. The embedded `third` payload stores the binary digests,
readers' decisions and first plans. The `third-current` payload contains
the CLI's current alternatives. On the first run, the plans for all 234
excerpts matched those from the complete project files.
