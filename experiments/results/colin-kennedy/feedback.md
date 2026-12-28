# Feedback from reviewing RTB suggestions

[Browse the examples](index.html) · [Check the current results](current.md)

These are the reviewer's preferences and open questions. The blind votes
in **Study** remain independent. A preference here is evidence to test
against other functions, never an instruction to match a project or name.

## Requested boundaries

| Example | What the caller should show | What the helper should own |
| --- | --- | --- |
| [GoogleStyle.draw](index.html#8728ed/caller) | Choose the blocks, then add the header and footer. | Lines 156–169 take `blocks` and return `lines`. Keep the original spacing and length checks. |
| [_canonicalize](index.html#8df51c/caller) | Report a problem and remove a bad widget alias in the original loop. | Lines 586–601 decide what is wrong with one alias. A later nested function should only block moves that depend on it. |
| [SpatialInspector.describe_layout](index.html#a81240/caller) | Select the window and compose the report. | Separate cohesive sections, including the tab order at 822–841. Keep each section's text and corresponding data together. |
| [menu_path](index.html#ce577d/caller) | Decide whether to list, check or trigger. | Lines 1643–1670 walk the menu path. Three outputs need evidence that the same traversal produces them. |
| [Directive.run](index.html#fe2413/caller) | Retrieve the code and handle missing or failed lookups. | Lines 303–332 prepare the successful result, build the node, add optional links and return the finished list. Preserve logging and order. |
| [add_action](index.html#692aea/caller) | Choose the name, resolve the hierarchy and update the cache. | Lines 347–368 resolve, validate and normalize one key. The second lookup still runs when the first succeeds. No extra local needs to disappear. |
| [_simple_candidate](index.html#d56976/caller) | Keep the base record and the strategy tests together. | Move 204–210, 212–217 and 218–225 as a group. The default text strategy deserves the same treatment as the named branches. Each helper keeps its rejection reasons beside the fields it fills. Both blind reviewers found the original clear. |

The [locator comparison](index.html#d56976/rewrites) is a useful check
on the last preference. The guided rewrite makes all three choices
visible in eight lines. Sonnet preferred the unaided version twice,
citing the handoff of a partially built record and the value of reading
all the rejection rules together. Those are separate judgments from
the request to see the shorter dispatcher.

## Questions to investigate

- [get_block_order](index.html#9f5a91) has the same parser at 100–106 and
  112–118. The reading-time estimate cannot recognize duplication. The
  planner already identifies the two ranges with inputs `order_info` and
  `blocks`. A shared helper would need a separate check for equivalent
  operations under consistent renaming. The spelling `blocks` denotes the
  accumulator in the first copy and the input in the second. Preserve
  trimming, the first occurrence of each nonempty token and their order.
  The open question is whether a narrow reuse check belongs in RTB.
  In a limited scan of the 4,057 pinned definitions, 1,208 of 1,236
  matching pairs of branch endings with a direct return consisted of
  that single statement. Only three pairs had at least three outer
  statements. Requiring control
  flow and a temporary value initialized and read inside the range left
  this pair alone. One example gives little evidence for a general rule.
- [get_environment](index.html#ea742b) lines 415–435 take only
  `vim_force_python_version` and return `environment`. Keep the setting
  lookup, original cache key and global cache update outside. The narrower
  419–427 option only normalizes a version. Preserve the warning on an
  unsupported version and the original unmodified setting in its message.
  The original function declares a global. In a local probe replacing
  the global write with a cache call and removing the declaration, RTB
  chose exactly 415–435 and hid `force_python_version` and `exc`.
  The original remains quiet.

## When a suggestion adds little

- [_numbers](index.html#110771) should keep the loop with the entry check.
  Moving almost the whole function leaves little for the caller to say.
- [_build_palette](index.html#028444) should keep both color assignment
  loops together. Returning a partial palette and a loose disabled color
  forces the reader to understand the same rule twice.
- A caller that [collects dependency documentation links](../nested-links.md) can stop tracking
  `dependencies`. Splitting the collection into two calls in that caller
  brings the intermediate value back. A further split can live inside the
  collecting helper when useful.

## Other boundaries worth protecting

- [Sending alerts](../batching.md) should leave the empty case and
  total count visible. The helper can own the batch size, offsets,
  slicing, joining and sending, even though it returns nothing.
- [Path expansion](../forwarding.md) can pass a path into a helper and
  assign the returned path back to the same name. A local rebinding
  and a mutation of an object shared with the caller have different
  consequences. The helper can own both checks on the fallback and
  the calculation they protect.
- Use data flow to find a cohesive operation without requiring domain
  vocabulary. Preserve evaluation order and the number of calls, even
  when an intermediate has no name or its value looks redundant.
  Show one recommendation by default and keep alternatives separate.
  RTB only reports findings. All example calls are illustrative.

## Okay to leave alone

These are the original **Leave alone** marks. The reviewer was tentative
about `event_filter` and `get_start`. This is a browsing preference.
It does not suppress lint findings or change study votes.

[event_filter](index.html#66a76d) · [setup](index.html#496f1f) ·
[search_selection](index.html#c28f0d) · [get_start](index.html#e3e62e) ·
[_main](index.html#c36b99) · [_text_to_tree](index.html#46df06) ·
[Raises._make_lines](index.html#d72dbf) ·
[Sequence._get_range_point](index.html#28bb85) ·
[do_pickrun_motion](index.html#ae46e1) · [_build_palette](index.html#028444) ·
[_get_reader_header](index.html#1d78fb)
