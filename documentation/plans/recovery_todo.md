# TODO: boundaries that recovery still misses

wanna-split finds 41 of the 48 clear boundaries in the
[recovery cases](../designs/self_evaluation.md#2-does-wanna-split-find-the-boundaries-of-readable-functions).
The other 7 are known misses. The tests stop anything found from getting lost,
so work through this list in any order. The
[report](../../experiments/results/recovery.md) covers what was already tried.

## Clear boundaries to find

Three blind readers looked at every case. At least two of them chose exactly
these lines each time, so a person can see them.

- [ ] [`duplicate-requires`](../../experiments/cases/duplicate-requires/source.py)
  13–24 describes the duplicates. It needs three inputs and ends a short
  function. The support for this one is the cleanest, so start here.
- [ ] [`import-mover`](../../experiments/cases/import-mover/source.py) 47–66
  checks the namespaces. It needs three inputs and has no result. Recognizing a
  step that collects problems and raises them finds it, but no other function
  backs up such a rule yet.
- [ ] [`insert-attribute`](../../experiments/cases/insert-attribute/source.py)
  27–37 adjusts a prefix in place. It needs two inputs and has no result.
- [ ] [`phase-finalise`](../../experiments/cases/phase-finalise/source.py) 39–59
  orders the dependencies. wanna-split starts one line earlier, at a list that only this
  step reads.
- [ ] [`publish-message`](../../experiments/cases/publish-message/source.py)
  12–17 parses a host and a port. It has two results and replaces its input.
- [ ] [`swap-packages`](../../experiments/cases/swap-packages/source.py) 7–18
  removes the deprecated packages. It needs three inputs and has no result.
- [ ] [`version-bump`](../../experiments/cases/version-bump/source.py) 10–34
  bumps the version. It needs four inputs and wanna-split stops at three. A fourth input
  found nothing else and brought 36 more wrong suggestions.

Another 21 boundaries are missed that are not clear. The
[full table](../../experiments/results/recovery.md#every-boundary) gives the
reason for each.

## Reviewed gallery answers that differ

Three functions that the review marked "leave alone" get a suggestion. Three
more get other lines. One keeps its lines but hides one more name. They are
recorded in
[`differences.json`](../../experiments/results/colin-kennedy/differences.json).
Decide for each one if the new answer is acceptable.

- [ ] [`2744b0`](../../experiments/results/colin-kennedy/index.html?set=second#2744b0)
  is marked "leave alone" and gets 286–290 and 302–311.
- [ ] [`08340b`](../../experiments/results/colin-kennedy/index.html?set=fresh#08340b)
  is marked "leave alone" and gets 545–550 and 552–559. Both blind readers chose
  these ranges.
- [ ] [`0c4f49`](../../experiments/results/colin-kennedy/index.html?set=fresh#0c4f49)
  is marked "leave alone" and gets 261–274. Both blind readers chose a similar
  range.
- [ ] [`00b3da`](../../experiments/results/colin-kennedy/index.html?set=second#00b3da)
  gets 4674–4688 instead of 4680–4686.
- [ ] [`69c14c`](../../experiments/results/colin-kennedy/index.html?set=second#69c14c)
  gets 745–755 and 757–763 instead of 745–752.
- [ ] [`ea742b`](../../experiments/results/colin-kennedy/index.html#ea742b)
  gets 419–435 instead of 415–435.
- [ ] [`5731f4`](../../experiments/results/colin-kennedy/index.html?set=second#5731f4)
  gets the same lines with one more hidden name, `a`.

## Fewer wrong suggestions

wanna-split disturbs 9 of the 37 readable callers, and 1 in 4 of other people's
functions. This matters more than finding more boundaries.

- [ ] Raise `_BAR` in [`fit_evidence.py`](../../experiments/fit_evidence.py).
  Before the merge, going from -0.7 to -0.45 lost 4% of the found boundaries and
  disturbed 16% fewer callers. An editor test has to show which of the two
  matters more.
- [ ] Stop suggesting a range only because it looks plausible. Before the merge,
  known shapes without evidence matched an author about one time in ten. Some
  older tests require them, so decide about those tests first.

## Look at what the code is about

wanna-split only sees how values flow. More facts about that, more flexible models and
more functions to learn from stopped helping.

- [ ] Use the words in the code. Counting those that appear only inside a range
  disturbs 18% fewer callers, but it lost 6 of 32 clear boundaries.
- [ ] Try a language model as a second opinion on ranges that wanna-split already
  considers safe. This is untested. wanna-split itself never calls a model, so it would
  have to be a separate tool.

## Rules without a test

Removing these rules from the planner makes no small test fail. Find an example
that needs the rule, or remove the rule.

- [ ] A range does not start with a value that nothing reads (`starts_unread`).
- [ ] A range with a value that a nested function shares stays (`pins`).

## When you solve one

1. Run `cargo test --test recovery`. It names every case that changed.
2. Remove the boundary from `missed` in
   [`clear.json`](../../experiments/cases/clear.json) and update or delete the
   `gap.json` of the case.
3. Tighten the limits in `recovery_never_gets_worse`.
4. Remove the item from this list.
