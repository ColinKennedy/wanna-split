# Checking the revised suggestions

[Browse the current plans](index.html) · [Inspect the new comparisons](revisions.json) · [Read the original study](findings.md)

The blind readers agreed that 21 functions were clear. The study build
flagged four. The current build leaves all 21 quiet. On the 15 functions both
readers wanted to split, the number with a suggestion rises from seven to
ten. A flag only means the planner found an operation. The proposed
boundary can still differ from what a reader wanted.

The counts include every example in each sample. **Leave alone** hides
marked examples when browsing and has no effect on the analyzer or votes.

| What to inspect | Current first plan | What the reader can check |
| --- | --- | --- |
| [Block spacing](index.html#8728ed/caller) | 141–146 and 156–169 | The class method can take `blocks` and return `lines`. Header and footer choices stay visible. The block lookup remains a separate suggestion. |
| [Alias validation](index.html#8df51c/caller) | 586–601 | A helper can report a problem without deciding when to report the error or delete the alias. The nested resolver remains in its original scope. |
| [Menu traversal](index.html#ce577d/caller) | 1643–1670 | Both readers chose this range. The lookup, label matching and submenu traversal move together. The caller keeps the empty-path, list, check and trigger decisions. |
| [Layout report](index.html#a81240/caller) | 785–793, 801–812, 814–820, 822–841 and 843–859 | Both readers independently chose the tab-order range at 822–841. RTB also suggests measurement, rows, columns and label pairs. The last two sections both append text and return structured data. |
| [Recursive help](index.html#06b0fb/caller) | 45–54 | Usage formatting moves behind one call. Traversal and recursion stay together. |
| [Numbers](index.html#110771), [palette](index.html#028444) and [summary](index.html#a48786) | No suggestion | Inspect **Study** to see the former guard-only caller, split palette updates and final join. |
| [Plugin downloads](index.html#0a2b0a) | No suggestion | The caller would have to unpack two collections, convert one and immediately pack both again. |

## Does the guidance help Haiku?

Each request begins with `revise this function for readability`. Each
guided arm adds the RTB Review text to the same baseline request. Haiku
5.5 writes the candidates in fresh sessions. Sonnet 5.6 sees the source
and anonymous candidates in both orders, using the [rubric on disk](../../judge-v2.md).
The two orders are a check for presentation bias on one pair.

| Fresh comparison | Caller | Implementation | Overall | Behavior checks |
| --- | --- | --- | --- | --- |
| [Layout](index.html#a81240/rewrites) | Guided | Guided | Guided | 14 per version |
| [Widget aliases](index.html#8df51c/rewrites) | Unaided | Different votes | Unaided | 12 per version |
| [Menu traversal](index.html#ce577d/rewrites) | Guided | Unaided, tie | Guided | 29 scenarios and 828 injected failures per version |

The guided layout caller names all five operations and also separates
the header and tab selection. The unaided version keeps the report
inline. Both alias rewrites extract the same `_alias_problem` helper.
The unaided version also names `resolve_change` in a later loop, which
both votes favored. In [separate comparisons](read-change.md) against the
originals, both rewrites of all three functions won in both orders.

For `menu_path`, the guided caller replaces the traversal with one
`_walk_menu_path` call. The unaided caller keeps the loop and extracts
`_find_by_label` and `_next_menu`. Both votes favor the guided caller.
One vote favors the unaided implementation for making the matching
rule easier to edit. The other ties the implementations. Both identify
the same misleading docstring in the guided helper. After a match,
`current` can be the newly opened menu or submenu. The comparison keeps
the submitted text intact.

The checks use controlled stand-ins. They compare results, mutations,
ordered calls and failures. The layout scenarios assume a stable registry.
The unaided layout rewrite reads `self._registry` later, which could
matter for an effectful lookup. The [menu tests](../../test_menu_path.py)
use ordinary lists for roots, check the first of duplicate labels and
inject a failure at every recorded callback, including after a trigger.
These checks do not run a complete Qt application.
Method excerpts use an `if True` wrapper to preserve indentation and
line numbers. The layout checks bind the methods to a stand-in inspector.

### Checking repeated calls in the spacing loop

The [spacing comparison](index.html#8728ed/rewrites) offers three pairs
in its trial menu. All six rewrites pass the same 13 ordinary output and
state checks. Recording the calls to `len` and `six.moves.range` reveals
differences. The table shows how many of the 13 traces match exactly.

| Guidance | Guided | Unaided | Sonnet's readability preference in both orders |
| --- | ---: | ---: | --- |
| Ranges and general instructions | 4 | 4 | Guided |
| Preserve each length check | 6 | 4 | Guided |
| Specify once before the loop, even for empty input | 13 | 4 | Unaided |

The first guided rewrite caches the length and replaces the spacing
loop with list multiplication. The second moves the setup measurement
into the loop, dropping it on empty input. The third preserves both
sites and the injected failures. Its unaided counterpart misses the
exception raised by the second length check. Sonnet tied the callers
and preferred the unaided implementation. **All three votes remain
exploratory** because at least one candidate changes observable behavior.
The [regression tests](../../test_spacing.py) check the call sequence
on reviewed versions and exercise the observed failure modes.

The example calls illustrate the interfaces. Their names are supplied by
the viewer. RTB reads source and emits ranges, inputs, outputs and effects.
The **Study** choice retains the original proposals, votes and comparisons.

## How often did a first plan change?

The rerun uses the same 361 parseable files from 21 pinned repositories.
Of 4,057 definitions, 303 received a suggestion originally and 288 receive
one now. There are 26 new abstentions, eleven new suggestions and five
changed first plans on previously flagged functions. The 1,068 definitions
with 12–60 body lines have 181 suggestions in the study and 183 now.

| Independent readings of each original | Study flagged | Current flagged | Current quiet |
| --- | ---: | ---: | ---: |
| Both clear | 4 | 0 | 21 |
| Both want a split | 7 | 10 | 5 |
| Both want another change | 4 | 4 | 4 |
| Different verdicts | 11 | 10 | 14 |
| **Total** | **26** | **24** | **44** |

The 92 additional follow-up reviews concentrate on short callers and
matched comparisons. Across all 160 excerpts, 24 first plans change.
Nineteen become quiet. Sonnet previously rated 17 of those proposals
**skip** and two **revise**. The 160 excerpts match the first plans
from their complete files. The [refresh command](../../../documentation/designs/self_evaluation.md#reviewing-recommendations-on-original-functions)
can check the gallery from the embedded sources alone.

The feedback on these examples informed the rules. These counts measure
the effect of the changes on a selected sample. They cannot predict the
improvement on new projects or how an editor will use a suggestion.
