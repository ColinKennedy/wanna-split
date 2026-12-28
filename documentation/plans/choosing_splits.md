# Finding cohesive private helpers and testing the resulting callers

RTB is a Python linter. Its job is to show an editor where a private helper
could take ownership of a complete operation. A reader should be able to
describe the main steps, their order and the result with the helpers closed.
Opening a helper should explain one of those steps.

The primary consumer is an AI coding agent. Keep the report legible for
people and include detailed evidence where it helps the editor. RTB never
edits source, generates helper names, invokes a model or applies fixes.
The separate evaluation command below asks Claude to produce experimental
rewrites in a fresh directory.

The [self-evaluation design](../designs/self_evaluation.md) describes the
runnable tests, current results and the distinction between recovering a
boundary and improving the rewrite.

## Gallery review priorities

Use the [review gallery](../../experiments/results/colin-kennedy/index.html)
to judge what the caller still explains after an extraction. Keep the
[review notes](../../experiments/results/colin-kennedy/feedback.md) and
the original blind votes separate. Pin the top plan on the complete
function and test the same structural evidence under different names.
For each useful split, include a near miss that should stay together.

| Example | Requested boundary and reason |
| --- | --- |
| [Writing settings](../../experiments/results/colin-kennedy/index.html#a0b392) | Move 132–137. Keeping load, update and save visible justifies moving most of the method. Keep the mapping assignment in the caller and restore the lock on exactly the original path. |
| [Collecting test names](../../experiments/results/colin-kennedy/index.html#d23de9) | Move 73–81. Keep dispatch by node type in the caller. The helper owns both the direct lookup and the fallback. An unrelated nested function should not veto this range. |
| [Parsing block order](../../experiments/results/colin-kennedy/index.html#9f5a91) | Show 100–106 and 112–118 as two calls to one helper. Compare the operations and binding roles across both sites. Reading time alone cannot establish equivalence. |
| [Downloading repositories](../../experiments/results/colin-kennedy/index.html#0a2b0a) | Move 900–924 together. Keep the root and rejected list in the caller. Show explicitly that the helper appends to that list while returning the downloaded repositories. |
| [Choosing an environment](../../experiments/results/colin-kennedy/index.html#ea742b) | Move 415–435 with one input, the original version setting. Preserve the warning, cache key and cache update. |
| [Configuring dynamic modules](../../experiments/results/colin-kennedy/index.html#0acac3) | Isolate 445–449. The detailed filtering in this single statement interrupts the higher-level steps around it. |
| [Setting environment fields](../../experiments/results/colin-kennedy/index.html#bbdfa5) | Try 53–75 as one operation. The decomposed version fields and their recombination belong together. Leave unrelated configuration outside. |
| [Updating the assignment widget](../../experiments/results/colin-kennedy/index.html#349b1f) | Show both 424–432 and 434–442 in one plan. Selecting the reference object and populating the widgets are separate operations. |
| [Converting search results](../../experiments/results/colin-kennedy/index.html#3e3af2) | Move 69–86. One input drives the sentinel check and repeated index offsets in the final result. Keep the search visible and reject simple guard-and-return wrappers. |
| [Building a dashboard payload](../../experiments/results/colin-kennedy/index.html#156886) | Move 159–172. The caller should read as validation, payload creation and writing the template. Keep the tag calculation, row defaults, summary, evidence and escaping together. |
| [Resolving widget references](../../experiments/results/colin-kennedy/index.html#8df51c) | Keep the existing 586–601 validation split. Also move 605–625 with just `layout` as input. The helper binds `aliases` and owns the nested `resolve`, which captures both `aliases` and `layout`. Keep reference collection, start rewrites and step rewrites in order. Reject a callback that escapes or depends on an unaccounted-for binding. |

Keep the earlier [requested boundaries](../../experiments/results/colin-kennedy/feedback.md#requested-boundaries)
covered, including spacing between blocks, widget validation, layout
sections, menu traversal, optional links, key resolution and strategy bodies.
For the comparison prompt, reward a helper that makes a dependency
disappear from the caller. Separating two steps inside that helper can
be useful later. Exposing the intermediate result again in the caller
can defeat the purpose of the first split.

### Leave alone

Hide these 30 examples by default while reviewing. Keep the browsing
filter independent of whether RTB reports a recommendation. The
[linked list](../../experiments/results/colin-kennedy/feedback.md#okay-to-leave-alone)
identifies each function.

- `66a76d`, `496f1f`, `c28f0d`, `e3e62e`, `c36b99`, `46df06`, `d72dbf`,
  `28bb85`, `ae46e1`, `028444`, `1d78fb`
- `0119d6`, `2c3703`, `915d42`, `40cf39`, `2b95cc`, `a48786`, `cad394`,
  `138b70`, `28c548`, `55e96c`, `54c74f`, `110771`, `682550`
- `8c5ffe`, `342e30`, `1853fc`, `a96ff5`, `89e7fb`, `da9d49`

The reviewer is tentative about `66a76d`, `e3e62e`, `40cf39` and `342e30`.
In `a96ff5` the exception handler returns from the caller. An extraction
would need to communicate that control decision. In `110771` moving the
whole loop would leave little besides a type check. In `028444` the two
loops implement one rule and a partial palette would leak across the call.

### Boundary under review

In [README generation](../../experiments/results/colin-kennedy/index.html#382772),
the reviewer asks whether 1073–1079 earn a separate call. The range takes
`plugins`, `root` and `sort`, hides `table_data` and `tables`, and returns
`middle`. A name such as `_load_and_format_plugin_tables` signals the
possible downloads. Preserve the empty result, ordering, sorting and exact
newlines. RTB finds this boundary when the three inputs have bindings
outside the earlier file read. A context manager can suppress exceptions,
so do not assume an input written inside its suite is always available
afterward. Keep this recommendation available for reader review.

## Decisions and open questions

- Prefer precision. Silence is a valid result even for a very long function.
  An editor may interpret any finding as an obligation to change the code.
- Recommend only contiguous statements in the same block, preserving their
  order. Never recommend regrouping interleaved operations. Even a seemingly
  independent lookup can raise or have side effects.
- Start with structural evidence. A variable that disappears into one
  cohesive helper is valuable evidence without a dictionary of domain terms.
  Also look for [operations that hide no local names](#operations-that-hide-no-local-names).
- Analyze multiple levels. Present one complete plan per function by default.
  Allow `--maximum-plans 3` to request up to three distinct alternatives.
  Whether the default shows just the outer level or the full hierarchy
  depends on the refactoring experiment.
- Reconsider the [existing split rules](../designs/splits.md), weights,
  thresholds and codes as needed. Keep old results reproducible and avoid
  silently assigning new meanings to old diagnostics.
- Leave the role of [reading time](../designs/reading_time.md) open.
  Measure its effect on discovery, ranking, reporting and CI separately.
  A confident split and an independent warning about length answer different
  questions.

## Work backward from the caller

In a publishing workflow the reader may need only these operations.

```python
metadata = _read_metadata(package)
session = _create_session(repository)
upload(session, metadata)
```

The directory, filename, path and raw contents belong to reading metadata.
Credentials and session setup belong to the other helper. The caller keeps
the results that connect the steps. Hiding the upload inside a generic
`_process` call would make the workflow harder to recover.

Compare an invoice calculation. Subtotal, discount and tax may each be
one obvious call. Returning all three from a helper adds an interface and
can obscure a straightforward formula. Keep arithmetic, precedence,
fallbacks and ordering visible when they explain the operation. The editor
judges whether a good name exists. The analyzer supplies evidence for that
decision.

## Search for related work

Compare a search starting from local values with the current enumeration of
statement ranges. Use the same safety checks for both so that differences in
coverage can be attributed to the search.

1. Track definitions and their reachable uses, including loop back edges,
   conditional assignments, exception paths and values captured by closures.
   Separate successive values of the same name. Count a name as hidden only
   if the revised caller can forget it entirely.
2. Walk backward from a value used by another step. Gather its producers and
   the intermediates consumed inside that work. Stop at shared inputs and
   compare smaller boundaries at intermediate results. Consider effects and
   coherent runs of guards as additional starting points.
3. Project each candidate onto whole neighboring statements. Reject any
   candidate requiring reordering. If the enclosing interval contains other
   work, evaluate the whole interval for cohesion and safety. Never silently
   move the intervening statements out of the way.
4. Compute inputs, outputs, private locals, mutations, possible missing
   values and control obligations for every boundary. Keep behavioral
   uncertainty separate from cohesion and readability. A high score cannot
   compensate for a known unsafe extraction.
5. Compare complete sets of disjoint or strictly nested ranges. Reject
   partial overlaps. Recompute interfaces from the inside out using proposed
   calls in place of inner ranges. Count each disappearing name once per
   caller. Measure the work left in every helper and in the original caller.
   Include the unchanged function in the comparison.
6. Check small functions against exhaustive enumeration. Measure candidate
   counts and runtime on large blocks and deep nesting before choosing search
   limits. Record which reference candidates are lost at generation, safety
   filtering, ranking and display.

### Operations that hide no local names

The [current planner](../designs/splits.md#parameters-the-caller-only-passes-through)
rewards repeated uses of a parameter that stay within one operation. In
[`expand_paths`](../../experiments/holdout/rez/expand-paths/source.py#L20-L36)
the caller passes `fallback` once and keeps the decision about when to
resolve a relative path. The helper owns both checks and the calculation.
The [targeted comparison](../../experiments/results/forwarding.md) separates
the effect of showing that boundary from the effect of explaining it.

Test the following questions on new functions, keeping the examples used
to select the rule out of the confirmation sample.

1. Does the bonus improve the top plan when all candidate ranges are
   available with and without it? Compare ranking alone, then eligibility
   with one hidden name. Measure whether the caller can forget a rule and
   whether the helper name tells a reader where that rule lives.
2. Do the guards protect the same operand? Compare direct parameter reads
   with repeated reads of the same field or constant key. Sharing a
   container is weak evidence, as in
   [booking](../../experiments/cases/booking/source.py). Keep parameters
   needed for errors in the interface even when they earn no credit.
3. Does the smallest complete operation beat its neighbors? Compare
   leaving checks inline, hiding checks alone and grouping them with the
   work they protect. Test that a decision applicable to every path
   remains visible when only one branch needs a helper.
4. Keep expressions intact. Check that a named temporary and a nested call
   lead to comparable recommendations. Trace call counts, order and
   failures at each step. Inferring purity, caching an expression or
   moving it outside its branch would change the question.

### Multiple outputs

Compare two dependency structures with identical signatures.

```text
package → path → contents → document → name
                                    ↘ version

package → path → contents → name
package → tags → latest   → version
```

In the first case both outputs use the same parsed document. In the second
they share only a caller input. Compare the internal producers shared by
the outputs with those unique to each. Discount common external inputs
such as `self`, `context`, `arguments` or a widely used receiver based on usage,
independent of spelling. Check for a small shared prefix followed by two
substantial independent operations.

Prefer a small interface. Allow related outputs when keeping them together
avoids duplicating work. Compare separate helpers before accepting several
outputs. Packaging unrelated results into a tuple or new class does not
reduce the information crossing the boundary.

### Cases that can fool a score

| Case | What to check |
|---|---|
| Linear chain of assignments | Every cut may have one input and one output. Abstain if no boundary stands out. |
| Long parser or configuration list | A common receiver can make independent declarations look connected. Preserve scanability. |
| Three checks that only raise | A validation helper can hide zero locals. Check order, exceptions and whether each condition needs to be visible. |
| Dense expression without locals | Track missed opportunities separately from validation. Expression splitting is outside the initial statement search. |
| Huge clean suffix | Check whether the caller becomes a wrapper or loses a key decision, as in the [package bump example](../designs/read_that_back.md). |
| Many tiny helpers | Charge for every new name, navigation step, argument, unpacking operation and early-return check. |
| Large mixed helper | Compare the resulting helper with several smaller operations. Test the existing 65% penalty and 75% cutoff against adding unrelated lines. |
| Long identifiers | Repeat analysis after consistent, scope-aware renaming of locals. Compare boundaries separately from changes to reading time. |
| Repeated lint runs | Check whether following the first recommendation causes further unnecessary fragmentation. |

### Behavioral checks

Extend the [control-flow experiments](returns_raises_and_codes.md). Compare
values, externally visible mutations, call order, exception types and
arguments, and cleanup on failure. Test both the proposed interface and the
editor's actual rewrite.

- Exercise aliases, `value = items.pop()`, ordinary calls that mutate an
  argument, and ignored method results that have no side effects.
- Exercise a handler or `finally` reading a partial update, an unknown context
  manager suppressing an exception, and an input unbound on a skipped path.
  Passing an input eagerly can introduce an exception.
- Distinguish fallthrough, bare return, explicit `None`, false values and
  unconditional termination. Check loops, bare raises and early returns
  whose continuing path needs an output.
- Cover deferred generators passed through a call, captured rebinding,
  shadowed builtins, global and nonlocal writes, `locals()`, `eval()`,
  zero-argument `super()`, yields, awaits and asynchronous cleanup.
  Decline a recommendation when preserving the relevant behavior is unclear.

### Boundaries that recovery misses

The [recovery cases](../designs/self_evaluation.md#2-does-rtb-find-the-boundaries-of-readable-functions)
miss 63 of 75 original boundaries. The current planner recovers argument
parsing and path resolution in `import-mover` while keeping its nested
definition in place. The remaining counts group each missed boundary by
its main obstacle, including obstacles after a scope check.

| Missed | Why the range is not suggested | Example |
|---:|---|---|
| 11 | It qualifies, but the function is skipped or another range wins | `cached-root`, `github-pull-request` |
| 12 | It gives nothing back and is not one of the accepted loops or groups of checks | `intersphinx-mapping`, `batch-report` |
| 11 | It hides too few names, often because two helpers use the same name | `plugins`, `import-mover` |
| 8 | One step does not feed the result, such as a check, a log line or a list that is created and filled in one statement | `test-request`, `insert-attribute` |
| 6 | It contains a `return` of the whole function | `cycles`, `dependencies` |
| 6 | It changes or conditionally replaces an input | `pip-options`, `version-bump` |
| 6 | It is a single statement, such as a search with `for` and `else`, or needs four inputs | `help`, `phase-finalise` |
| 3 | It needs five inputs or gives back more than two values | `shared-namespaces`, `batch-report` |

Reused names deserve a look first. Inlined and hand-written code both repeat
names such as `name` and `path`, and tracking each value separately is already
part of the [search](#search-for-related-work). Precision still comes before
coverage. A rule that recovers more boundaries has to be compared on the
readable callers too, where 8 of 37 already get a suggestion.

## What an editor receives

A plan is a complete choice. It can contain several helpers. Identify
original line ranges, nesting, inputs, outputs, hidden names, state changes
and exact caller obligations. Keep text and JSON consistent. For example,
the outer level of the shipping fixture could read as follows.

```text
shipping_quote   Plan 1
  Lines 2–9     order, carrier → rate
    Hides destination, raw_code, compact, prefix, zones, zone, rates
  Lines 11–18   order, carrier → kilograms
    Hides grams, item, quantity, unit_weight, packaging, packed
  Keep the final cost calculation and minimum in the caller.
```

When showing deeper levels, identify the parent and give the order of
extraction using original coordinates. When alternatives are requested,
label them mutually exclusive and instruct the editor to choose at most one.
Collapse near duplicates. Do not fill a quota with weak suggestions.
Measure whether agents mix alternatives, misunderstand a return protocol,
ignore useful advice or follow poor advice too literally.

## What the comparisons support

The [inlining exercise](reading_time_and_splits.md) asks whether RTB can
recover recognizable steps after their bodies replace their calls. The
[control flow checks](returns_raises_and_codes.md) ask whether moving those
steps preserves behavior. Neither compares two plausible ways to organize
the same source.

The Claude session `rtb` reports a separate comparison of 425 files with
blind rankings. The unit of generalization is the original function. Many
files are variations of the same task. The figures below summarize the
session's results. The corpus and grading scripts are outside this repository.

| Pair being judged | Agreement on 13 tuning functions | Agreement on 6 held-out functions |
|---|---:|---:|
| Rewrite versus fully inlined source | 100% | 100% |
| Top third versus bottom third of rewrites | 87% | 64% |
| Two rewrites, using the experimental score | 77% | 57% |
| Two rewrites, using the 30-second target | 56% | 51% |

These numbers measure agreement with grader preferences. They do not measure
how often an editor improves code after receiving RTB output. The six cases
give little support for letting a score choose a single best rewrite. Further
experiments on those same cases count as tuning.

One revealing example is a 52-second argument parser. A reader looking for
an option can scan a single list of declarations. Splitting creation,
optional flags and validation across helpers adds places to search. Reducing
the longest reading time rewards that change even when graders prefer the
list together.

The [inlining exercise](reading_time_and_splits.md) recovered 19 of 21
boundaries at half overlap and 13 nearly exactly on eight tuning functions.
Use that as a development check. The 22-second `_bump` and 52-second parser
are useful opposing cases for the time gate.

## Run a controlled Claude comparison

From the workspace root with Cargo and an authenticated Claude Code CLI,
run the following command. Append `--dry-run` with a fresh output path to
inspect prompts without making model calls.

```powershell
cargo run -p rtb-eval -- --model haiku --case experiments/cases/shipping --guidance first.txt --guidance deep.txt --repeat 1 --out runs/shipping-haiku
```

Use `--model sonnet`, `--model opus` or a full Claude model ID with a new
output directory for each run. Each repetition makes one unaided request
plus one independent request per guidance file. Three models with two
guidance files and three repetitions cost 27 requests. Use Claude for all
refactoring. The local CLI supports single requests with tools disabled,
JSON responses and no session persistence. Consider ACP if later experiments
need interactive editor sessions.

The runner sends the case's complete `source.py` and the selected guidance
to Claude. Use fixtures cleared for that purpose. It shuffles conditions
within each repetition, saves anonymous modules in `review/` and stores
prompts, condition labels and response metadata in `key/`. Keep the key
away from graders. Preserve the requested and resolved models, costs and
failures. A failed generation is a recorded outcome. The runner never
executes generated Python.

Inspect the candidates before running the shipping behavior check. This
command executes every Python file in the review directory with local
permissions. Use an isolated environment for untrusted code.

```powershell
python -I -B experiments/cases/shipping/check.py runs/shipping-haiku/review
```

### Shipping pilot

The [fixture](../../experiments/cases/shipping/source.py) has 78 words and
takes 23.4 seconds under the existing RTB estimate. The default skips it.
With `--soft-limit 1` the neighboring checkout's release binary recommends
lines 2–9 and 11–21. The latter includes the minimum charge. The hand-written
[first-level](../../experiments/cases/shipping/first.txt) and
[nested](../../experiments/cases/shipping/deep.txt) guidance instead end
the weight calculation at line 18. These are reference inputs, independent
of any future algorithm.

In one trial with `claude-haiku-5-5`, the unaided rewrite made four helpers
and left destination and postal-code lookup in the caller. First-level
guidance produced two helpers. Nested guidance produced three, including
the inner weight sum while skipping the suggested prefix helper. All three
kept the minimum visible and matched 19 examples covering rounding, rates,
minimums and failures. This checks the experiment machinery. There was no
blind preference vote and one example cannot establish which display wins.

## Decide what actually helps

1. Collect fresh complete files with behavioral tests. Include short
   mixed functions, coherent long ones, tangled long ones, flat workflows,
   repeated checks, shared and independent outputs, failure defaults and
   negative cases where leaving the source alone is best. Reserve untouched
   functions for confirmation. Keep variants of one original together.
2. Map an independent, well-rated rewrite to contiguous reference boundaries.
   Withhold names, rewrites and grades. Mark examples needing reordering as
   outside the supported search. Compare unaided edits, current RTB output
   including explanations, and reference guidance before tuning the planner.
3. Compare the proposed planner's outer level and full hierarchy with the
   same underlying plan. Separately test one plan versus three alternatives.
   Keep the source, task, model, context, passes and behavior requirements
   fixed within each comparison. Allow unchanged submissions. Run Haiku,
   Sonnet and Opus separately and repeat trials to expose variability.
   Check where the editor puts each intermediate. Distinguish keeping the
   operation together, splitting inside it, promoting its steps to the
   caller and ignoring the suggestion. A judge's preference alone cannot
   tell which instruction the editor followed.
4. Test the time gate independently. Compare unrestricted discovery with
   30/45-second gating, time used only for priority, and no time signal.
   Include functions where RTB stays silent. Track missed useful clusters,
   needless edits and hard failures with no actionable split. Decide whether
   time deserves an independent warning or CI failure from these results.
5. Freeze the [rubric](../../experiments/judge-v2.md) and the displays before
   using untouched functions. Exclude the seven pilot functions, their
   [alert](../../experiments/results/batching.md) and
   [nested](../../experiments/results/nested-links.md) variants, and the
   [40 evaluated functions](../../experiments/results/holdout.md) from any
   new confirmation set. Exclude the
   [recovery cases](../../experiments/cases) as well once their misses have
   guided a change to the planner.
   Check behavior before grading. Report invalid output, refusals, failed
   checks and unchanged submissions by condition. Randomize passing pairs,
   hide model and guidance labels and include the original as a control.
   Ask readers to summarize the workflow with helpers closed, locate a
   specific rule, then inspect helper quality. Record preference, ties,
   reasons and snippets. For shipping, ask where the minimum applies and
   how an unknown destination affects the rate.
6. Summarize wins, ties, losses and regressions per original function and
   model. Report following the caller and changing the same rule separately
   alongside overall preference. Distinguish extracting a recommended
   helper from gains in local simplification, comments or docstrings.
   Report coverage and precision. Track hidden names, interface
   sizes, helper count, depth, reading time, cost and instruction adherence
   as diagnostics. A shorter caller or closer adherence alone cannot win.
   Inspect disagreements and confirm on fresh examples before setting
   thresholds.

If reference guidance helps and computed guidance does not, locate the
stage that discarded useful boundaries. If neither improves on the unaided
editor, test feedback on a boundary the editor selects. Keep the proposed
default of one plan unless the evidence warrants
revisiting it. Leave uncertain results open.
