# Does wanna-split spot the batching loop in `send_alerts`?

The [saved Deep request](alerts1.md#deep--unaided) recommended endpoint
resolution and line collection. The send loop never reached the editor
as a recommendation. Both the loop and the loop with its setup require
four inputs. The planner rejected both at its three-input limit.

![Haiku callers before and after the batching recommendation](alerts-before-after.png)

The left rewrite matches the original losing submission byte for byte.
In the right rewrite, the other helpers are unchanged. The editor moves
the limit lookup, slicing and send into the new helper. It keeps the
early return and count in the caller.

## The change in guidance

For the [original source](../cases/alerts/source.py), the fixed Deep
request adds only these lines. Review adds only the first line.

```text
Lines 23-26: (config, endpoint, lines, send) -> call for side effects in place
  Keep internal: chunk, limit, start
```

The [planner](../../wanna-split/src/splits/planner.rs) recognizes an input used
only as the callback that consumes work from the loop. The fourth input
still appears in the interface. A global call with four data inputs, five
inputs including a callback, shared mutations and discarded calculations
all fail the [regression tests](../../wanna-split/tests/delivery.rs).

## Six repetitions of one function

Each of three Review trials and three Deep trials gives Haiku the same
source and the same editing request, starting with
`revise this function for readability`. Each trial uses three independent
sessions in shuffled order. The two guided sessions append either the
previous or the fixed advice. Each of the 18 candidates passes the same
[101 behavior scenarios](../check.py), including an absent limit with
no alerts, a last partial batch and a failure on the second send.

| Guidance | Batching inside a helper | Helper has a private name |
| --- | ---: | ---: |
| Unaided | 0 of 6 | 0 of 6 |
| Previous wanna-split | 0 of 6 | 0 of 6 |
| Fixed wanna-split | 6 of 6 | 5 of 6 |

One Review rewrite spells the helper `send_in_chunks` without an underscore.
The tests observe behavior of the entry point and do not require a private
name. The original unaided pilot rewrite did extract batching. The six
new unaided edits demonstrate how much output can vary on the same task.

Sonnet uses the [frozen rubric](../judge-v2.md) on each pair in both
orders. The judge sees the same source and complete anonymous candidates.
The totals below count each pair once.

| Comparison | First option wins | Second option wins | Tie | Disagreement |
| --- | ---: | ---: | ---: | ---: |
| Fixed vs previous wanna-split | 6 | 0 | 0 | 0 |
| Fixed wanna-split vs unaided | 5 | 0 | 0 | 1 |
| Previous wanna-split vs unaided | 5 | 0 | 0 | 1 |

In the direct comparisons, both votes in all six trials favor the new
caller and tie on changing the implementation. Both displays have the
same total against fresh unaided edits. The direct comparisons expose a
difference that the aggregate baseline score misses.

## Retesting the original loss

Deep trial 2 reproduces the [old guided edit](alerts1.md) exactly and
changes only batching and spacing in the fixed edit. Comparing that fixed
version against the **original unaided rewrite** gives one vote each.
Both votes prefer the unaided implementation for changing a rule. Its
endpoint lookup stays together, and it passes `limit` directly to the
sender. The original unaided prompt predates the shared instruction about
existing globals. This comparison answers a question about the specific
two edits and stays separate from the six controlled trials.

The [complete record](batching.json) includes all edits, exact prompt
additions, decoded votes, both presentation orders and the archived
comparison. These trials measure a targeted fix on one known example.
They contribute no votes to the [fresh-function sample](holdout.md).
