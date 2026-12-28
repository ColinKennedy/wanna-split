# Checking the revised suggestions

[Browse the current plans](index.html) · [Review feedback](feedback.md) · [Inspect the new comparisons](revisions.json) · [Read the original study](findings.md)

The blind readers agreed that 21 functions were clear. The study build
flagged four. The current build flags two, [the locator dispatcher](index.html#d56976)
and [plugin downloads](index.html#0a2b0a). On the 15 functions both readers
wanted to split, the number with a suggestion rises from seven to fifteen.
A flag only means the planner
found an operation. The proposed boundary can still differ from what a
reader wanted.

The counts include every example in each sample. **Leave alone** hides
marked examples when browsing and has no effect on the analyzer or votes.
All 30 default marks are quiet. The remaining 38 blind reviews have
recommendations. This is a selected review queue, so its distribution
is different from the full set of project sources.

| What to inspect | Current first plan | What the reader can check |
| --- | --- | --- |
| [Block spacing](index.html#8728ed/caller) | 141–146 and 156–169 | The class method can take `blocks` and return `lines`. Header and footer choices stay visible. The block lookup remains a separate suggestion. |
| [Widget aliases](index.html#8df51c/caller) | 586–601 and 605–625 | Check one alias and leave reporting and removal in the loop. The second helper takes only `layout`. It creates `aliases`, defines `resolve` and calls it while rewriting references. |
| [Menu traversal](index.html#ce577d/caller) | 1643–1670 | Both readers chose this range. The lookup, label matching and submenu traversal move together. The caller keeps the empty-path, list, check and trigger decisions. |
| [Code include](index.html#fe2413/caller) | 303–332 | The caller handles lookup failures, then returns the result of building nodes and optional links. The helper keeps the conditional unindent and all logging in place. |
| [Action hierarchy](index.html#692aea/caller) | 347–368 | Both readers chose this range. The caller sees one validated cache key. The second lookup can replace the result of the first. |
| [Locator strategies](index.html#d56976/caller) | 204–210, 212–217 and 218–225 | All three choices stay visible. Each helper can return either a populated record or a reason for rejection. The two blind readers liked the original. |
| [Layout report](index.html#a81240/caller) | 785–793, 801–812, 814–820, 822–841 and 843–859 | Both readers independently chose the tab-order range at 822–841. wanna-split also suggests measurement, rows, columns and label pairs. The last two sections both append text and return structured data. |
| [Recursive help](index.html#06b0fb/caller) | 45–54 | Usage formatting moves behind one call. Traversal and recursion stay together. |
| [Numbers](index.html#110771), [palette](index.html#028444) and [summary](index.html#a48786) | No suggestion | Inspect **Study** to see the former guard-only caller, split palette updates and final join. |
| [Plugin downloads](index.html#0a2b0a/caller) | 900–924 | Return the repositories and append rejected URLs to the caller's list. This keeps the root choice and row conversion visible at the cost of passing a mutable list. |
| [Settings write](index.html#a0b392/caller) | 132–137 | Loading and changing the mapping stay visible. Temporary unlocking, writing and restoring the lock stay together. |
| [Test identifiers](index.html#d23de9/caller) | 73–81 | Return the names collected on one branch, including the fallback for missing attributes. |
| [Block-order parser](index.html#9f5a91/caller) | 100–106 and 112–118 | One helper serves both branches. Each branch still selects its own input. |
| [Python environment](index.html#ea742b/caller) | 415–435 | Only the original setting crosses into the lookup. The caller still owns the cache. |
| [Dynamic modules](index.html#0acac3/caller) | 445–449 | Hide detailed buffer filtering in one setup call. The caller still chooses the source, position and encoding. |
| [Version fields](index.html#bbdfa5/caller) | 53–75 | All writes derived from the version parts stay together. The independent field assignment stays outside. |
| [Assignment widgets](index.html#349b1f/caller) | 424–432 and 434–442 | Choose one reference object, then populate its widgets. The caller still uses that object to update labels. |
| [Vim positions](index.html#3e3af2/caller) | 69–86 | The search produces one boundary. The helper converts a missing result and both endpoints into the expected return format. |
| [Dashboard payload](index.html#156886/caller) | 159–172 | The helper builds and escapes the payload. The caller checks for rows and writes the template inside the original context manager. |
| [README table section](index.html#382772/caller) | 1073–1079 | Keep header and footer visible. One operation loads the data, handles an empty table and formats the body. |

## Does the guidance help Haiku?

Each request begins with `revise this function for readability`. Each
guided arm adds the wanna-split Review text to the same baseline request. Haiku
5.5 writes the candidates in fresh sessions. Sonnet 5.6 sees the source
and anonymous candidates in both orders, using the [rubric on disk](../../judge-v2.md).
The two orders are a check for presentation bias on one pair.

| Recorded comparison | Caller | Implementation | Overall | Behavior checks |
| --- | --- | --- | --- | --- |
| [Layout](index.html#a81240/rewrites) | Guided | Guided | Guided | 14 per version |
| [Widget aliases, validation and resolution](index.html#8df51c/rewrites) | Guided | Guided, tie | Guided | 9 scenarios and 70 injected failures per version |
| [Widget aliases, validation only](index.html#8df51c/rewrites) | Unaided | Different votes | Unaided | 12 per version |
| [Menu traversal](index.html#ce577d/rewrites) | Guided | Unaided, tie | Guided | 29 scenarios and 828 injected failures per version |
| [Locator strategies](index.html#d56976/rewrites) | Unaided | Unaided, tie | Unaided | 10 scenarios and 13 injected failures per version |

The guided layout caller names all five operations and also separates
the header and tab selection. The unaided version keeps the report
inline. In [separate comparisons](read-change.md) against the originals,
both rewrites of the layout, alias and menu functions win in both orders.

For widget aliases, both versions in the earlier trial extract an
`_alias_problem` helper. Sonnet favors the unaided version for also
naming the per-change operation. With the current two ranges, guided
Haiku instead leaves a loop to report and remove invalid aliases, then
calls `_resolve_layout_widgets(layout)`. The closure and its captured
`aliases` stay together. The unaided caller still contains both nested
definitions and the rewriting loops. Both votes favor the guided caller.
Its entry point loses its type annotations, which the
[behavior checks](../../test_widget_aliases.py) do not cover.

The current trial also uses the runner's shared response-format and
behavior instructions. The earlier prompt lacks these instructions.
Each pair has its own fresh baseline. The change in votes alone cannot
isolate the effect of adding the second boundary.

For `menu_path`, the guided caller replaces the traversal with one
`_walk_menu_path` call. The unaided caller keeps the loop and extracts
`_find_by_label` and `_next_menu`. Both votes favor the guided caller.
One vote favors the unaided implementation for making the matching
rule easier to edit. The other ties the implementations. Both identify
the same misleading docstring in the guided helper. After a match,
`current` can be the newly opened menu or submenu. The comparison keeps
the submitted text intact.

For `_simple_candidate`, Haiku follows all three ranges. Its unaided
version adds spacing and renames two locals. Sonnet prefers seeing the
rejection rules and fields in one place in both orders. It also points
out the cost of passing a partially built dictionary to each helper.
Against the original, the split wins once and ties once. The unaided
version ties twice. The [locator tests](../../test_simple_candidate.py)
check the returned fields in order, rejection messages and failed
widget lookups. The two requests share the runner's instructions to
preserve behavior, evaluation order and the public API.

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
the viewer. wanna-split reads source and emits ranges, inputs, outputs and effects.
The **Study** choice retains the original proposals, votes and comparisons.

## How often did a first plan change?

The rerun uses the same 361 parseable files from 21 pinned repositories.
Of 4,057 definitions, 303 receive a suggestion in the study and 302
in the current build. There are 26 new abstentions, 25 new suggestions and six
changed first plans on previously flagged functions. The 1,068 definitions
with 12–60 body lines have 181 suggestions in the study and 196 now.

| Independent readings of each original | Study flagged | Current flagged | Current quiet |
| --- | ---: | ---: | ---: |
| Both clear | 4 | 2 | 19 |
| Both want a split | 7 | 15 | 0 |
| Both want another change | 4 | 4 | 4 |
| Different verdicts | 11 | 17 | 7 |
| **Total** | **26** | **38** | **30** |

The 92 additional follow-up reviews concentrate on short callers and
matched comparisons. Across all 160 excerpts, 116 receive a suggestion
and 37 first plans differ from the study. Eighteen become quiet, sixteen
gain a suggestion and three have different boundaries or interfaces.
Sonnet previously rated 16 of the eighteen removed proposals
**skip** and two **revise**. The 160 excerpts match the first plans
from their complete files. The [refresh command](../../../documentation/designs/self_evaluation.md#reviewing-recommendations-on-original-functions)
can check the gallery from the embedded sources alone.

The feedback on these examples informed the rules. These counts measure
the effect of the changes on a selected sample. They cannot predict the
improvement on new projects or how an editor will use a suggestion.
