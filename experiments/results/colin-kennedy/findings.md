# When should wanna-split suggest a helper?

[Browse the original functions](index.html) · [Compare the three disputed splits](examples.html) · [Inspect the decisions](results.json)

This report describes the frozen study build. The [current comparison](current.md)
uses the same functions. Select **Study** in the gallery to see the exact
plan reviewed here.

The strongest suggestions let the caller name a finished operation and then
use its result. The weakest suggestions hide many variables while leaving
the caller with a guard, a conversion or a half-finished object.

The most useful question is what the reader can still learn from the code
around the call. A single return can express a whole record, a choice, or
just a conversion. Those cases deserve different treatment.

## Three examples to judge first

| Original | What happens if the suggested lines move? | My call |
| --- | --- | --- |
| [`_numbers`](examples.html#110771) | The caller checks the mapping and hands off all iteration and validation. | Keep it together. If the rules grow, consider a helper for one value. |
| [`_build_palette`](examples.html#028444) | A helper returns a partly built palette and the one remaining color needed to finish it. | Keep both loops in the same place. |
| [`GoogleStyle.draw`](examples.html#8728ed) | wanna-split picks a lookup and its error. The missed spacing loop takes the collected blocks and produces lines. | Extract the spacing loop as a class method. Leave header and footer assembly visible. |

These are **hand-constructed comparisons**. wanna-split only recommends ranges.
I chose the names and wrote the comparison versions. In fresh Sonnet
sessions, with A and B reversed, the original won both times against the
literal wanna-split split for [numbers](https://github.com/ColinKennedy/clew/blob/37a001614b2b3af8c8d4e55215d77469851ff402/src/clew/matrix.py#L54-L67)
and [palette construction](https://github.com/ColinKennedy/qtpy-mcp/blob/5a302590c0fb7ce2182253d2c7331b61e75df169/src/qtpy_mcp/probe/environment.py#L30-L54).
Returning `_validate_and_convert_entries(value)` directly also lost. Validating
one entry at a time tied the original and beat both whole-loop versions.

For [drawing blocks](https://github.com/ColinKennedy/auto_docstring/blob/dbca838630faf410a277069aedbecb82cfeedae9/parsing/visit.py#L135-L174),
the spacing-only version beat the original and the lookup-only version in
both orders. Adding the lookup to the spacing version earned one preference
and one tie. The 25 number, 9 palette and 13 spacing probes per version
cover such details as error order, palette writes and the number and order
of length checks. [All versions and votes](examples.json) use the
[change rubric](read-change.md).

## Does wanna-split interrupt readable code?

The scan covered **4,057 definitions across 361 Python files in 21
repositories** from [ColinKennedy](https://github.com/ColinKennedy).
wanna-split recommended a split in **303 definitions (7.5%)**. Among the 1,068
definitions with 12–60 body lines, 181 received a recommendation (16.9%).
These numbers measure how often the linter speaks.

For an estimate less affected by example selection, I drew 120 of those
1,068 definitions without consulting wanna-split's verdict. Haiku and Sonnet
separately read the numbered source using the [original-code rubric](read-originals.md).
Both would leave 60 functions alone. **wanna-split stayed quiet on 53 and flagged
7 of those 60.** A fresh Sonnet session then saw the seven specific
proposals. It declined four, would revise one and would accept two.

| Random sample of 120 | wanna-split flagged | wanna-split quiet |
| --- | ---: | ---: |
| Both would leave the original alone | 7 | 53 |
| Both want some split | 2 | 14 |
| Both prefer another sort of change | 1 | 3 |
| Different judgments | 4 | 36 |

The [keyboard chord](https://github.com/ColinKennedy/qtpy-mcp/blob/5a302590c0fb7ce2182253d2c7331b61e75df169/src/qtpy_mcp/probe/keyboard.py#L271-L293)
is an example I would leave alone. Extracting just the modifier-release
loop separates it from the corresponding press order. Conversely, both
readers considered [`Asset.get_str`](https://github.com/ColinKennedy/ways/blob/1eb44e4aa5e35fb839212cd8cb1c59c714ba10d3/src/ways/parsing/resource.py#L106-L143)
clear, yet a query for the missing required tokens looked useful once
the reviewer saw its exact boundary. Initial readability and the value
of a specific change are separate judgments.

This is an AI review of a sample. It has no human ground truth. Two
projects, `clew` and `qtpy-mcp`, account for 97 of these 120 definitions.
The [sample and guard audit](audit.json) includes the pinned source links,
first plans and reasons. Seven cases overlap the main panel and one
overlaps the follow-up. Keep these samples separate.

## How the viewer's 68 examples were selected

I sought variety across projects. The panel includes 23 findings selected
by a stable hash, up to two per project with a 12–60 line finding. It adds
the two cases whose outer ranges changed from the earlier planner build,
25 similarly sized quiet definitions from the same projects, eight quiet
examples from other projects and ten additional unique nominations or
controls. The set deliberately overrepresents findings and potential misses.
The same 68 plans, including abstentions, appeared when each definition
was analyzed separately with its original line numbers.

Each original went to one of three Codex reviewers and to a separate
Sonnet session. They saw a short ID and source beginning at the definition,
without the wanna-split verdict, source path, decorator lines or enclosing module.
The [second rubric](read-boundaries.md) asks a fresh Sonnet session to
judge all the outer ranges of the first plan as a unit.

| Blind review of the original | wanna-split flagged | wanna-split quiet |
| --- | ---: | ---: |
| Both would leave it alone | 4 | 17 |
| Both want some split | 7 | 8 |
| Both prefer another sort of change | 4 | 4 |
| Different judgments | 11 | 13 |

Of the 26 first plans, Sonnet would **use 7, revise 8 and skip 11**. Of
the four flagged functions that both readers considered clear, three
plans received a skip and one a revision. The ten cases where both
readers wanted exactly the same lines are especially instructive. wanna-split was
quiet on five, suggested different ranges on four and included the exact
span plus another suggestion on one.

- [`load_library`](index.html#0119d6) stayed quiet. The loop collects every
  diagnostic before raising. That policy is easy to check in one place.
- [`_help_map_lines`](index.html#06b0fb/study) contains the desired 45–54 plus
  an extra extraction of recursion. The best single range ranks third.
  The study scorer assigns 10
  to formatting and 12 to recursion. Combining them scores 22.
- [`AutoWaiter.ensure_ready`](index.html#019882) shows a useful smaller
  split. Both readers chose a three-output snapshot, above the planner's
  cap. The smaller Qt Quick geometry conversion mirrors the ordinary
  window conversion while hiding five local names.
- [`MayaBehaviorControl.assign`](index.html#a0b392) stayed quiet. The
  proposed write to the node is an effect with no output outside a loop.
  The study candidate rules
  exclude it. An extraction must preserve when locking and writing happen.
- [`add_action`](index.html#692aea) stayed quiet. Hierarchy resolution
  produces one cache key yet hides no locals. The current checks require
  stronger evidence. The later context lookup still runs after a fallback.

## What the editor actually did

The [existing runner](../../src/main.rs) sent one pair per chosen function
to `claude-haiku-5-5`. Both requests start with `revise this function for readability`
and share the same source and behavioral constraints. The guided request
adds the current Review text for one plan. A tool-free `claude-sonnet-5-6`
session saw the [judge rubric](../../judge-v2.md) and the two complete
anonymous edits. A fresh session saw the reverse order. Each pair counts
once. Two different votes count as a disagreement.

| Compare versions | Preferred rewrite | Guided vs original | Unaided vs original | Checks per rewrite |
| --- | --- | --- | --- | ---: |
| [Highlight fixtures](index.html#d376a7/rewrites) | Guided | Guided | Unaided | 5 |
| [CLI help](index.html#06b0fb/rewrites) | Guided | Guided | Tie | 5 |
| [Typed names](index.html#33bcb1/rewrites) | Unaided | Disagreement | Unaided | 21 |
| [Input summary](index.html#a48786/rewrites) | Tie | Tie | Tie | 19 |
| [Number validation](index.html#110771/rewrites) | Tie | Tie | Tie | 25 |
| [Palette](index.html#028444/rewrites) | Tie | Tie | Tie | 9 |

Both arms passed 84 probes each using reviewed function definitions,
standard-library code and local stand-ins. The probes compare results,
exceptions and selected ordered effects. They cannot prove equivalence.
The original-versus-edit comparisons use the separate change rubric so
the original appears once without a label.

These six deliberately chosen trials give **two guided wins, one unaided
win and three ties**. In the help example, Haiku extracted only the
formatter and kept recursion visible. In the loss, Haiku retained
`_outside_messages(text, kind)` at the call site even though wanna-split included
it in the suggested helper. In all three ties the editor kept the proposed
regions inline. Advice that is ignored can still waste review effort.

## What remains in the caller?

Of the 303 findings, 53 contain one top-level range that takes every
statement except the final return, excluding the docstring. Two were in
the main panel. Without seeing the hypothesis, Sonnet reviewed the other
51 and 41 additional single-range suggestions matched by project and
similar body length.

| Review group | Use | Revise | Skip |
| --- | ---: | ---: | ---: |
| All 51 additional return-only cases | 7 | 2 | 42 |
| The 41 with a match | 7 | 2 | 32 |
| Their 41 comparisons | 9 | 6 | 26 |

A blanket suppression would lose useful extractions such as
[`LayoutNotes.to_dict`](index.html#bf3872), where the final expression
still describes an entire record. A narrower exploratory check identifies
14 cases across all 53 where the return merely converts the output to a
container, joins it with a literal separator, or packs exactly the output
names into a tuple. Sonnet skipped 13 and would revise one. No first plan
in this group earned an unconditional yes. This pattern was identified
after review and needs independent validation.

The [guard audit](audit.json) found three further cases with just a
raising guard, a helper and its result passed straight back. Sonnet
skipped all three, including [`_pixels`](https://github.com/ColinKennedy/qtpy-mcp/blob/5a302590c0fb7ce2182253d2c7331b61e75df169/src/qtpy_mcp/probe/_qt_image.py#L71-L81)
and [`split_using_subitems`](https://github.com/ColinKennedy/sequencer/blob/f033d6c6020e0224b350de2b99978c2502239431/sequencer.py#L1364-L1401).
Treating a guard that chooses an alternative operation the same way
would require extra care.

## The spacing miss

The study dependency check
requires every local producer to contribute to an output. The unused
`blocks_len = len(blocks)` at 157 fails that check because 161 calls
`len(blocks)` again. Asking for 20 plans still showed only the lookup.

A scratch build let one unused, interior assignment to a simple call
travel with a single-output operation when the same call appeared again
later inside it. The unused name gave no credit. Both evaluations stayed
in order. The scratch build obtained **156–169** in the first plan on the
original source and retained 141–146. Only this finding changed across
the 361 files. The [current comparison](current.md) covers the narrower
rule that now handles this case.

## Scope and reproducibility

The [decision file](results.json) records immutable GitHub snapshots,
file counts, reviewer judgments, alternatives, exact editor guidance,
rewrites and votes without CLI session metadata. The HTML pages work
offline. The source and model files are local research material.

The initial selection used non-fork public repositories with Python as
their primary language and GitHub size at most 5,000 KB. It left out
`rez_developer_packages`, `rez_packages-respawn` and `ftrack-connector-legacy`.
The file filter skips named test, fixture, documentation, vendor, CI,
example, demo and benchmark directories plus common test and packaging
filenames. One additional file [failed to parse](https://github.com/ColinKennedy/auto_docstring/blob/dbca838630faf410a277069aedbecb82cfeedae9/blocks/numpy/common_block.py#L5).
No downloaded repository was imported or installed.

Counts include methods and nested definitions. Body length counts
nonblank, non-comment lines after any leading docstring. The random audit
sorts eligible definitions by SHA-256 of `project/path:line:qualified_name`
before using Python 3.13 `random.Random(138437).sample(population, 120)`.
Findings use the first outer plan. Every range uses inclusive source
line numbers. Candidate code shown in the comparison views has its own
line numbers. This analysis concerns unmodified originals. The separate
inlining tests answer a different question about recovering known boundaries.
