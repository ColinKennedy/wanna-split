# Repeating the 40-function comparison

Read the [protocol](protocol.md), inspect [the results](../results/holdout.md)
or open the [offline viewer](../results/holdout.html). Choose a function
to compare the two callers. The viewer can expand docstrings, show entire
modules, reveal the conditions and show both sets of votes.

The first 20 functions come from [Rez developer packages](rez/sample.json)
at `33d13d42`. The sample excludes the files in `readable_examples.txt`
and the original fixtures. These functions come from 20 different modules
and support local checks using [service fakes](rez/checks.py). The other
20 are [CPython 3.13.17 excerpts](stdlib/README.md) from 19 modules
covering numerics, collections, parsing, formatting, paths, text and
in-memory compression. Their bodies have 12–61 lines of code excluding
blank lines, comments and docstrings. The [standard library checks](stdlib/checks.py)
exercise the four functions with recommendations. The sample favors varied,
testable top-level functions. Each excerpt retains its signature,
comments and docstring. The manifest paths and inclusive lines identify
the original text. Imports and surrounding definitions stay out of the
editing prompt.

## Inspect or reproduce

Run from the workspace root with Python 3.13 and Cargo. The preview
builds the binaries, generates all prompts locally and checks the
[frozen settings](frozen.json). The SHA-256 digest of
[the requests](requests.sha256) includes all 40 functions, including
the ones where wanna-split stays silent. It ignores line-ending differences and
the randomized order of the conditions. A later analyzer build can replay
the sample only if the saved prompts still match.

```powershell
python -B -m experiments.holdout.study preview --out runs/holdout-preview
python -B -m unittest experiments.holdout.test_study experiments.holdout.stdlib.checks
```

Live editing and judging use a signed-in Claude Code CLI. Use a fresh
directory for generation. It repeats the local preview before contacting
Claude. The original comparison makes 22 editor requests and 20 judge
requests. Use `--jobs 1` to run sequentially.

```powershell
python -B -m experiments.holdout.study generate --out runs/holdout-repeat
```

Inspect the generated files in each case's `review/` directory before
running the checks. The checks execute those files locally. Use isolation
for untrusted code. The check stage records the result and file digest
for each arm. A syntax or behavior failure returns a nonzero exit status.
The judge skips failed pairs and checks that the files still match the
ones reviewed. The judge stage also returns a nonzero status for skipped
or incomplete pairs. The exporter includes recorded failures.

```powershell
python -B -m experiments.holdout.study check-reviewed --out runs/holdout-repeat
python -B -m experiments.holdout.study judge --out runs/holdout-repeat
python -B -m experiments.results.holdout_export runs/holdout-repeat --output runs/holdout-repeat/results.json
python -B experiments/results/holdout_view.py --input runs/holdout-repeat/results.json
```

The exporter verifies the two requests, raw model IDs, complete candidate
text and anonymous judge prompts in both orders. It omits local session
metadata. The published [results file](../results/holdout.json) and viewer
work without the private run directories. To rebuild the original viewer
from that file, run `python -B experiments/results/holdout_view.py`.
