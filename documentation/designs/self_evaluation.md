# How wanna-split evaluates its recommendations

A useful recommendation lets a reader follow the operation with the helpers
closed and find a specific rule when they need to change it. Three tests
separate the editor's response, wanna-split's recovery of known boundaries and the
quality of a rewrite made from an inlined function.

Run commands from the workspace root with Cargo and Python 3.13. The live
tests also use a signed-in Claude Code CLI. Only the experiment runner calls
Claude. The linter reads Python and prints recommendations.

## 1. Does wanna-split help an editor improve a function?

The [runner](../../experiments/src/main.rs) gives each condition a fresh,
tool-free Claude session with the same Python source. The baseline starts
with the exact request `revise this function for readability`. Both arms
receive the same response format, public API and behavioral constraints.
The guided request appends the linter's rendered text. Neither arm receives
the rubric or an example answer. The runner randomizes order and saves the
exact prompts, model responses and condition labels under `key/`. The
anonymous Python files are under `review/`.

For example, this creates four shipping rewrites, including the baseline.

```powershell
cargo run -p wanna-split-eval -- --case experiments/cases/shipping --model haiku --styles ranges,caller,deep --out runs/shipping-a
```

Inspect generated files before executing any behavior check. The checks run
Python with local permissions. Use an isolated environment for untrusted
code. Generation and judging alone never execute generated Python.

```powershell
python -I -B experiments/cases/shipping/check.py runs/shipping-a/review
cargo run -p wanna-split-eval --bin judge -- runs/shipping-a --model sonnet --reverse
```

Run the judge only after the checks pass. For the other synthetic cases use
`python -I -B experiments/check.py runs/alerts-a alerts` or
`python -I -B experiments/check.py runs/booking-a booking` with the
corresponding run directory. The fixtures cover rounding and minimums,
filtering before deduplication, batch sizes, overlapping reservations,
ordered validation errors and failing callbacks.

### What the judge sees

The [judge](../../experiments/src/bin/judge.rs) reads
[the rubric from disk](../../experiments/judge-v2.md) on every run and
saves a copy in `judgments/rubric.md`. Claude sees the starting source and
both complete anonymous candidates in one prompt. The labels, guidance and
readable reference stay hidden. The rubric asks for three verdicts.

1. Can a reader follow the entry point with the helpers closed? A value
   that only feeds the next step may be a detail the reader can skip.
   A value that explains a decision or effect can earn its place even
   when the caller uses it once.
2. How easily can a reader find and change the same concrete rule in each
   implementation? The judge considers helper contents and navigation.
3. Which version is better overall? A meaningful caller advantage takes
   priority. With comparable callers, ease of changing the rule decides.
   A substantial cost inside a helper can outweigh a small caller gain.

The judge can tie on each question and reports behavior risks separately.
The first question asks the judge to reason from the visible calls alone.
The full implementations remain available in the same session.

Each guided version competes against the unaided version from the same
trial. With `--reverse`, a second independent session sees the opposite
order. Two matching preferences count as one win. Two ties count as a tie.
Different verdicts count as a disagreement. The runner decodes the labels
after voting and writes `judgments/results.json`. The fields
`caller_outcome`, `implementation_outcome` and `outcome` each have their
own votes. A missing baseline or malformed verdict is a failure.
An abstention by wanna-split produces no guided
candidate for that style.

Use `--rubric experiments/judge.md` for the original overall-only rubric.
To regrade a saved run with the default rubric while preserving its original
judgments, choose a fresh output directory name.

```powershell
cargo run -p wanna-split-eval --bin judge -- runs/shipping-a --model sonnet --reverse --output-name judgments-v2
```

| Display | What the editor receives |
| --- | --- |
| `ranges` | Original ranges and call interfaces |
| `caller` | Ranges, locals to hide and guidance about the caller |
| `deep` | Separate lists of calls in the caller and inside each optional private helper |
| `review` | Outer ranges with discretion to keep steps inline and simplify mechanics |
| `outline` | An explicit request to try one private helper per range |

### An independent sample of real functions

The [fresh-function comparison](../../experiments/holdout/README.md) uses
40 verbatim functions from Rez developer packages and CPython. Its
[protocol](../../experiments/holdout/protocol.md) fixes the selection,
one Review plan, the editor request and the judge before grading. It
counts abstentions in coverage and omits both model calls when wanna-split offers
no guidance. It keeps invalid edits in the report without asking for a
winner. A repeat must reproduce the exact editor prompts, up to line
endings and randomized presentation order.

The [results](../../experiments/results/holdout.md) include 29 abstentions,
one pair with two syntax errors and ten scored pairs. The guided edits win
six, the unaided edits win three and one ties. Only three of the guided
wins introduce an extra helper. The others involve a documentation
correction or simpler computations. The [viewer](../../experiments/results/holdout.html)
allows a reader to compare the two entry points before revealing the
labels and the judge's reasoning.

The [alert comparison](../../experiments/results/batching.md) measures
whether the editor follows a particular suggestion. It compares previous
guidance, current guidance and an unaided request within each repetition.
The [parameter comparison](../../experiments/results/forwarding.md) tests
path resolution with the previous advice, a new range and an explanation
of the range. It also checks one case where extraction adds little.
These targeted checks stay separate from the independent sample.

## 2. Does wanna-split find the boundaries of readable functions?

The recovery cases take a readable function, replace each call to a helper
with the helper's body and ask wanna-split for the original boundaries. The tests are
offline and need no neighboring checkout.

There are two sets. The
[19-pair gallery](../../experiments/results/colin-kennedy/rematch.md)
includes saved modules and hand-mapped ranges. Run
`python -B -m unittest experiments.test_gallery_refresh` to check them. The
separate recovery suite uses 37 pairs and mechanically generated ranges. The
rest of this section is about that suite.

```powershell
cargo test -p wanna-split --test recovery
python -B experiments/test_recovery.py
python -B experiments/test_inline.py
python -B experiments/test_extract.py
```

wanna-split gets every boundary of a function right in 16 of 37 cases and finds 47 of
75 boundaries. Of its suggestions, 77% are a boundary that the author chose.
The [report](../../experiments/results/recovery.md) lists every boundary.
These cases informed the rules, so they overstate how well wanna-split does elsewhere.
[Unfamiliar code](#real-functions-that-informed-nothing) gives a fairer number.

The [independent sample](../../experiments/results/colin-kennedy/detection.md)
measures detection outside these fixtures. wanna-split finds 18 of the 39 splits that
its readers want and flags 4 of the 42 functions that they leave alone. These
numbers may flatter wanna-split, because they were visible when the two limits on
[evidence](splits.md#when-evidence-needs-support) were chosen.

The first line of each `reference.py` names its origin. Most cases come from
`rez_developer_packages` at commit `33d13d42`, seven from Rez and one from
`uri_alab`. They include the functions listed in
`readable_examples.txt`, apart from two that repeat another
case and one that calls no helper of its own. The rest have control flow that
is hard to follow once it is flat. None of these repositories uses `match`, so
only the [inliner's tests](../../experiments/test_inline.py) cover it.

| Theme | Cases |
| --- | --- |
| Straight steps and guards | `archive`, `levels`, `symlinks`, `duplicate-requires`, `pip-options`, `version-bump`, `import-mover`, `pip-install`, `batch-report`, `package-help` |
| `try` with `else`, `finally`, nesting or re-raising | `repository-url`, `bump-results`, `dependency-tree`, `intersphinx-mapping`, `github-pull-request`, `publish-message`, `cached-root` |
| `for` with `else`, `break` and `continue`, or a search in nested loops | `links`, `plugins`, `ignored-packages`, `eggs`, `help`, `comments`, `dependencies`, `timestamps`, `absolute-imports`, `shared-namespaces`, `swap-packages`, `test-request` |
| `while`, worklists and deep nesting | `cycles`, `remove-comma`, `command-branch`, `insert-attribute`, `domain-states`, `phase-finalise`, `dist-dependencies`, `cache-daemon` |

### What a case holds

| File in `experiments/cases/<name>/` | Contents |
| --- | --- |
| `reference.py` | The original entry point, then the helpers to inline |
| `source.py`, `expected.json` | The inlined caller and the lines of each helper, both generated |
| `behavior.py` | Scenarios and fakes that run both versions |
| `gap.json` | What wanna-split suggests instead and why, if it misses |

The [inliner](../../experiments/inline.py) never runs wanna-split, so its boundaries
cannot drift toward what wanna-split finds. An early `return` becomes an assignment
that skips the rest of the helper. In a branch the rest moves into `else`. In
a loop it becomes a `break`, and the loop's `else` holds what came after it.
The inliner refuses a helper when it knows no equivalent, when a name clashes
with the caller or when a decorator would be lost. Comments in `reference.py`
settle the names that a person has to choose.

The [Python tests](../../experiments/test_recovery.py) regenerate every
snapshot and compare behavior through results, exceptions, changed arguments
and ordered external calls. The scenarios of a case must run every statement
of its `source.py`. They use fake services and cannot prove equivalence on
all inputs. The original four cases use eight
[shared scenarios](../../experiments/check_rez.py) each instead, and also go
through the command line.

The [Rust test](../../wanna-split/tests/recovery.rs) compares the first plan with the
expected lines. An extra suggestion counts as a miss. It also expects silence
on the original caller, which wanna-split gives in 28 of 37 cases. A miss needs a
`gap.json`. The test fails if wanna-split suggests anything other than what that file
says, including the right answer. **A passing run means that nothing changed.
It does not mean that every boundary is found.**

Some boundaries leave no room for taste. The helper has a clear result, and
moving an edge by a line would split something that belongs together.
[`clear.json`](../../experiments/cases/clear.json) names 48 of them and lists
the 7 that wanna-split still misses under `missed`. Losing any of the other 41 fails
the test, whatever `gap.json` says. Finding a missed one also fails until its
name leaves the list. The [TODO](../plans/recovery_todo.md) says what each of
them needs.

Both files can be generated again, and that would accept a loss. So
`recovery_never_gets_worse` holds limits that do not follow. They cover the
boundaries found, the wrong suggestions, the disturbed callers and the clear
boundaries that are missed. Tighten them after an improvement.

The rules behind these results have small examples of their own in
[`tests/`](../../tests/README.md), as Python files that show the code before and
after the split. The start of a topic's name says what it covers. `complete` is
about what makes a range a whole step. `steps` has copies, neighbors and last
steps, and `constructs` has what is safe to move. `combine` shows
[which suggestion wins](splits.md#how-the-planner-chooses-operations), a
recognized operation, evidence or a plausible shape. `caller_rules` has what stays
because the caller needs it. Most topics pair an example with one that differs in a
single detail. After adding a rule, take it out again and check that an example
changes.

### Add a case

1. Copy the entry point and its helpers verbatim into `reference.py`, with
   the entry point first and the origin in a comment on the first line.
2. Write `behavior.py`. The [checker](../../experiments/check_recovery.py)
   describes its two parts.
3. Run `python -B experiments/check_recovery.py <name>` to generate the
   snapshots and check them.
4. Run the Rust test. If it misses, record the suggestion and the reason in
   `gap.json`. Keep the case either way.

### Real functions that informed nothing

[`corpus.py`](../../experiments/corpus.py) inlines helpers in bulk, from any
folder of Python code. It divides the modules into a `tune` and a `confirm`
half. [`fit_evidence.py`](../../experiments/fit_evidence.py) learns the
[planner's weights](splits.md#the-best-choice) from `tune` alone. The
`confirm` half shows how wanna-split does on code that informed neither the weights
nor the rules.

```powershell
python -B experiments/corpus.py path/to/packages --out runs/packages
python -B experiments/fit_evidence.py runs/packages/tune
```

On 1,220 such functions wanna-split gets every boundary right in 120 and finds 247 of
1,536 boundaries. Of its suggestions, 27% are a boundary that the author chose.
It disturbs 302 of the 1,220 original callers. An author's choice is only one
good answer, so a different suggestion is not always a bad one.

### Suggestions have to keep the behavior

[`check_extraction.py`](../../experiments/check_extraction.py) carries out
each suggestion in the recovery cases and runs the scenarios of the case
before and after. [`extract.py`](../../experiments/extract.py) checks the
interface of every suggestion in a folder without running any of its code.
Both need the path of an wanna-split executable, and Python 3.12 or later.

```powershell
cargo build --release
python -B experiments/check_extraction.py target/release/wanna-split.exe
python -B experiments/extract.py target/release/wanna-split.exe runs/packages/tune
```

### Suggestions have to keep the order

[`replay.py`](../../experiments/replay.py) is the self-test for any code. It
carries out every suggestion and asks three questions.

- **place**: Is each range a run of whole statements from one block, with one
  call in its place? The test puts the helper's body back where the call is and
  compares the result with the original function. If they are equal, no
  statement has changed its position.
- **static**: Does `extract.py` find a value that gets lost on the way in or
  out, or an object such as `TemporaryDirectory` that cleans up too early?
- **replay**: Do both versions do the same things in the same order? Each
  function runs alone. Its globals, builtins, imports and arguments are fakes
  that write down every operation, so nothing touches a file or the network.

The first answer is a proof for the suggestion at hand. The third comes from a
sample of runs, so it can show that a range is wrong but not that it is right.
A range only counts as `matched` if the runs started each of its statements and
got past it. `partly run` and `never run` mean that nobody knows, and `not
carried out` means that the advice needs an edit that `extract.py` cannot make.

```powershell
python -B experiments/replay.py target/release/wanna-split.exe
python -B experiments/replay.py target/release/wanna-split.exe --fetch
python -B experiments/replay.py target/release/wanna-split.exe path/to/code --sample 400
```

The first command checks the snippets in `cases`, `holdout` and
[`tests`](../../tests/README.md) within seconds.
CI does the same as a unit test. The second adds the 30 pinned projects of
[`fresh_sample.py`](../../experiments/fresh_sample.py). Use `--known` instead
once they are there. Folders on the command line get a total of their own,
because wanna-split's rules were developed on the known code. The exit code is 1 if
any suggestion is wrong or gets no answer in time.

| Code | Plans | Ranges | In place | Matched | Unknown | Different |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Snippets and pinned projects | 3,947 | 5,083 | 5,081 | 4,888 | 195 | 0 |
| Sample of nine other codebases, before the rules for early results, local functions and generators | 2,674 | 3,650 | 3,650 | 3,525 | 125 | 0 |

The two ranges that are missing under "In place" are those that nobody carried
out. They are part of "Unknown".

With `--allow-reordering`, a suggestion can
[move one line first](splits.md#moving-one-line-first). The test takes that step
by itself and compares it with the original function, then compares the split
with the reordered function. Everything except the moved statement has to keep
its order. `extract.py` also decides on its own if the two sides share a name and
if a proven statement can run other code. A move that is called proven safe
fails the test if any run can tell. One that needs review may differ, and the
test only counts how often.

```powershell
python -B experiments/replay.py target/release/wanna-split.exe --known --allow-reordering
```

| Code | Proven safe | Matched | Needs review | Matched | Different | Never run |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Snippets and pinned projects | 14 | 14 | 42 | 11 | 30 | 1 |
| Rez, pydantic-ai, OpenUSD and the standard library | 35 | 35 | 120 | 33 | 87 | 0 |

The fakes write down every call and lookup, so most moves that need review
differ. That shows that the order changed, not that anybody would mind. After the
move, no split in the first row differs from the reordered function. In the
second row, two tests of the standard library do, in `test_dis.py` and
`test_generators.py`. They look at their own bytecode or at garbage collection. A
third, in `string_tests.py`, gets no answer in time.

[`sabotage.py`](../../experiments/sabotage.py) shows what an answer is worth. It
takes the same arguments, damages ranges that match and counts how often the
replay notices. The rates below come from 470 and 403 plans. They leave out damage
that obviously changes nothing.

| Damage | Pinned projects | Other codebases |
| --- | ---: | ---: |
| Two statements of the helper trade places | 97.8% | 97.2% |
| The call moves past a neighbor | 98.6% | 98.5% |
| An input is missing | 99.8% | 99.7% |
| An output is missing | 99.8% | 99.5% |
| The helper hides a temporary folder | 83.4% | 79.8% |

What goes unnoticed is often harmless, such as a folder that disappears right
before the function returns. Some of it is not, so `matched` is strong evidence
and no proof.

Neither check sees these differences.

- Self-cleaning objects are only known by the names in `extract.SELF_CLEANING`.
  Once other code gets hold of one, both checks assume that it stays alive.
- An object can live longer, because the caller still holds what it passed in.
- Code can look at the call stack or at the `__qualname__` of a nested function.
- The checks carry out the move alone. An editor who rewrites the code on the
  way can still change what it does.

## 3. Does guidance recover a readable caller after inlining?

The [end-to-end command](../../experiments/self_evaluation.py) runs every
reference case by default. Use a fresh output directory. The following
commands use one baseline and two guided conditions per case.

```powershell
python -B experiments/self_evaluation.py generate --model haiku --styles review,outline --out runs/rez-a
```

Inspect the generated modules in each case's `review/` directory before
running the next command. It executes those modules, checks their behavior,
then runs both orderings of the blind test and saves structural comparisons.

```powershell
python -B experiments/self_evaluation.py judge-reviewed --model sonnet --out runs/rez-a
```

Use `--case levels` on both commands to narrow the run. Generation supports
`--dry-run`, `--repeat N`, `--maximum-plans N`, Claude aliases including
`opus` and full model IDs. Dry runs only prepare prompts. With four cases
and two styles, one complete repetition normally makes 12 editor requests
and 16 judge requests. A failing case returns a nonzero status while other
cases continue.

[Structural comparison](../../experiments/structure.py) compares the caller
separately and matches helpers one-to-one using the calls and loops they
own. It ignores private helper names, method receivers, argument order
and statement ordering. A renamed local callable can change the result.
Identical groups are evidence of similar organization. They cannot establish
readability or correctness. The judge never sees this score.

## Reviewing recommendations on original functions

The [offline gallery](../../experiments/results/colin-kennedy/index.html)
keeps the source, original plans, blind judgments and rewrite comparisons
separate from the current planner output. Run the following from the root
to reproduce the current plans for all 556 embedded callers. These
include 160 originals and follow-ups, [48 fresh examples](../../experiments/results/colin-kennedy/index.html?set=fresh),
[10 build comparisons](../../experiments/results/colin-kennedy/index.html?set=changes),
[66 Batch 2 examples](../../experiments/results/colin-kennedy/index.html?set=second),
[234 Batch 3 examples](../../experiments/results/colin-kennedy/index.html?set=third)
and [19 pairs of inlined and original callers](../../experiments/results/colin-kennedy/index.html?set=rematch).

```powershell
cargo build --release -p wanna-split
python -B experiments/results/colin-kennedy/refresh.py
python -B experiments/results/colin-kennedy/refresh.py --check
```

The refresh command creates temporary modules without importing the code.
For excerpts it preserves coordinates and qualified names using empty enclosing
classes. The excerpts omit module bindings and the enclosing function's
locals. The [original comparison](../../experiments/results/colin-kennedy/current.md)
and [fresh project survey](../../experiments/results/colin-kennedy/fresh.md)
also check the pinned project sources. The sample command selects
functions by project, body length and deterministic rank before reading
any finding. Extra recommendations and differences between builds remain
separate from this independent sample.

In [Batch 3](../../experiments/results/colin-kennedy/detection.md),
**Results & method** compares a fixed sample of 96 functions across
builds. Both readers must agree on a split or on leaving the function
alone for it to count in the decision table. Any first plan counts as
a recommendation. A separate reviewer assesses the specific lines and
interface. The additional 138 examples stay outside the table.

The [rematch](../../experiments/results/colin-kennedy/rematch.md) retains
complete modules for each side of a pair. The refresh checks their hashes
and selects only the named caller. A first plan counts as detection.
Recovery requires an exact match between a top-level operation and a
manually mapped helper range. The viewer counts matches by caller and by
range and reports how often wanna-split also flags the original callers. These
pairs guide development and stay outside the independent sample.

The **Leave alone** button marks an example for later exclusion. The
original collection starts with 30 marks, Fresh 48 with 24 and Batch 2
with 23. The default hides marked rows. **Show all** and **Only marked** restore any
example. The button stays available for immediate undo when the current
example leaves the list. Each change is stored separately in the browser.
Direct links can still open hidden examples. Blind review ignores the
marks and recommendation filters. This includes all 68 original blind
reviews or all entries of the selected fresh collection.

In Batch 2, **No recommendations on first run** always opens the same
45 examples. It includes 15 requested splits, 7 approved close calls
and 23 leave-alone decisions. **Current wanna-split recommendations** filters
this group by the latest CLI results. **Changed since first run** compares
boundaries, interfaces, effects and nested operations. Human review
ideas remain available as a separate layer. The planner never reads
the gallery, the marks or the review text.

The independent recommendation filters use the first plan from the latest
saved CLI run. Each color marks one call site. **Preview caller** shows
one possible call per range with illustrative names. Two matching branch
endings can share a single helper. **Study** shows the earlier plan and its
judgment. Blind review hides recommendations until the reader asks to see
them. A vote about a specific plan only appears with that same plan.

The [gallery tests](../../experiments/test_gallery_refresh.py) compare all
556 examples and their alternatives with the real planner. All 66 Batch 2
examples have independent expectations for silence, exact ranges or
preservation of the complete approved plan. wanna-split differs from five reviewed
answers. It flags one function that should stay whole, picks other lines in
three and lists an extra hidden name in one.
[`differences.json`](../../experiments/results/colin-kennedy/differences.json)
records what it says instead and why. The tests expect that answer, and fail
once wanna-split agrees with the review, so the entry has to go.

Tests also pin representative interfaces, mutation targets and nested
recommendations. They check stored rewrite pairs and verify that a refresh
leaves the study untouched.
The [spacing tests](../../experiments/test_spacing.py) exercise empty input,
call order and failures on two reviewed implementations. The
[menu tests](../../experiments/test_menu_path.py) compare both reviewed
rewrites with the original using a stand-in menu tree. The
[locator tests](../../experiments/test_simple_candidate.py) check each
strategy's fields, rejection reasons and callback failures against the
original. The [widget alias tests](../../experiments/test_widget_aliases.py)
check reference resolution, callback order, mutations and injected
failures. The [review plan](../plans/choosing_splits.md#gallery-review-priorities)
and [reviewer notes](../../experiments/results/colin-kennedy/feedback.md)
keep requested boundaries and leave-alone decisions separate from the
blind judgments. The browser tests use Playwright for Python and a local
Chrome installation. They check the examples, call sites, filter counts,
saved overrides and the difference between a saved plan and a study vote.

```powershell
python -B -m unittest discover -s experiments -p 'test_*.py'
python -B experiments/results/colin-kennedy/test_view.py
```

## What the pilot establishes

[The complete records](../../experiments/results/pilot.md) include both
rewrites, the wanna-split guidance and each original judgment. The
[side-by-side viewer](../../experiments/results/comparison.html) shows
the same code under both rubrics. Haiku edits and Sonnet judges.
The first three styles share a baseline within each synthetic case. The two
Rez styles each have a fresh baseline. The first Rez trial prompted invented
imports, so the scored Rez comparisons give both arms the same constraint
about existing globals. The full prompts are in the records.

| Sample under the original rubric | wanna-split preferred | Unaided preferred | Disagreement | Same groups as reference, guided vs unaided |
| --- | ---: | ---: | ---: | --- |
| Synthetic, three styles across three cases | 1 | 6 | 1 | No reference |
| Rez, Review | 2 | 1 | 1 | 2/4 vs 0/4 |
| Rez, Outline | 1 | 3 | 0 | 4/4 vs 0/4 |

The [regrade](../../experiments/results/regrade.md) holds the rewrites,
model IDs and paired prompts outside the rubric fixed. Each row counts
the same 16 pairs once.

| Task | wanna-split preferred | Unaided preferred | Tie | Disagreement |
| --- | ---: | ---: | ---: | ---: |
| Original overall | 4 | 10 | 0 | 2 |
| Current overall | 10 | 3 | 1 | 2 |
| Following the caller | 10 | 2 | 1 | 3 |
| Changing a rule | 1 | 3 | 8 | 4 |

The [documentation links example](../../experiments/results/nested-links.md)
shows why the questions differ. A caller can collect links without carrying
resolved dependencies. A maintainer changing lookup precedence can still
benefit from a separate search function inside that operation. The example
also compares what the editor actually extracts with the suggested nesting.

wanna-split recovers all six boundaries of the four Rez cases in this pilot and stays
silent on their original callers. It does worse on
[other functions](#2-does-wanna-split-find-the-boundaries-of-readable-functions).
These examples inform the rules and the rubric. The 16
comparisons span seven starting functions and include repeated baselines.
The differences show sensitivity to grading and model variability. They
give no estimate of how much a planner change helps on unseen functions.
Review is the default style. The CLI and the evaluation runner both use
the [split planner](splits.md). The [report comparison](../../experiments/results/reading_time.md#checking-the-replacement)
checks that the same inputs produce the same recommendations across releases.
