# Feedback from reviewing RTB suggestions

[Browse the examples](index.html) · [Check the current results](current.md) ·
[Read the review plan](../../../documentation/plans/choosing_splits.md#gallery-review-priorities)

These are the reviewer's preferences and open questions. The blind votes
in **Study** remain independent. A preference here is evidence to test
against other functions, never an instruction to match a project or name.

## Requested boundaries

| Example | What the caller should show | What the helper should own |
| --- | --- | --- |
| [GoogleStyle.draw](index.html#8728ed/caller) | Choose the blocks, then add the header and footer. | Lines 156–169 take `blocks` and return `lines`. Keep the original spacing and length checks. |
| [_canonicalize](index.html#8df51c/caller) | Report a problem and remove a bad widget alias in the original loop, then resolve widget references. | Lines 586–601 decide what is wrong with one alias. Lines 605–625 take just `layout`. Keep the `aliases` binding, nested `resolve` and all its calls together after validation. |
| [SpatialInspector.describe_layout](index.html#a81240/caller) | Select the window and compose the report. | Separate cohesive sections, including the tab order at 822–841. Keep each section's text and corresponding data together. |
| [menu_path](index.html#ce577d/caller) | Decide whether to list, check or trigger. | Lines 1643–1670 walk the menu path. Three outputs need evidence that the same traversal produces them. |
| [Directive.run](index.html#fe2413/caller) | Retrieve the code and handle missing or failed lookups. | Lines 303–332 prepare the successful result, build the node, add optional links and return the finished list. Preserve logging and order. |
| [add_action](index.html#692aea/caller) | Choose the name, resolve the hierarchy and update the cache. | Lines 347–368 resolve, validate and normalize one key. The second lookup still runs when the first succeeds. No extra local needs to disappear. |
| [_simple_candidate](index.html#d56976/caller) | Keep the base record and the strategy tests together. | Move 204–210, 212–217 and 218–225 as a group. The default text strategy deserves the same treatment as the named branches. Each helper keeps its rejection reasons beside the fields it fills. Both blind reviewers found the original clear. |
| [MayaBehaviorControl.assign](index.html#a0b392/caller) | Load, change and save the settings. Line 129 is the mapping rule. | Move 132–137 even though they take up much of the method. Attribute setup, JSON conversion and temporary unlocking belong to the write. |
| [_get_defined_identifiers](index.html#d23de9/caller) | Dispatch by node type. | Lines 73–81 build and return the set of names, with a fallback when the direct lookup fails. |
| [get_block_order](index.html#9f5a91/caller) | Choose between the two input sources. | Lines 100–106 and 112–118 can share one parser. Preserve stripping, dropping empty entries, order and deduplication. |
| [_get_table_data](index.html#0a2b0a/caller) | Choose a root, download repositories, build the rows and return both tables. | Lines 900–924 own headers, filtering and downloads. Append rejected URLs to the original list and return the repositories. |
| [get_environment](index.html#ea742b/caller) | Read the version setting, check the cache and update it using the original setting. | Lines 415–435 use only `vim_force_python_version` and return `environment`. Preserve the original value in the warning. |
| [get_script](index.html#0acac3/caller) | Describe the setup at the same level as the other steps. | The single statement at 445–449 contains a detailed policy for including buffers. |
| [_run_houdini_setup](index.html#bbdfa5/caller) | Set version-dependent fields as one step. | Lines 53–75 use and recombine the same three version parts. |
| [update_appearance](index.html#349b1f/caller) | Choose a reference object and populate the assignment widgets before updating the rest of the interface. | Lines 424–432 select the object, including the missing-selection case. Lines 434–442 look up, order, filter and add the widgets. |
| [_get_buffer_context](index.html#3e3af2/caller) | Find a boundary and return its Vim representation. | Lines 69–86 take one input. Both the sentinel and the offsets belong to the conversion. |
| [write_agentic_html](index.html#156886/caller) | Validate the rows, build the data and write the template. | Lines 159–172 keep the intermediate tag list and the details of JSON construction and escaping together. |

The [locator comparison](index.html#d56976/rewrites) is a useful check
on the last preference. The guided rewrite makes all three choices
visible in eight lines. Sonnet preferred the unaided version twice,
citing the handoff of a partially built record and the value of reading
all the rejection rules together. Those are separate judgments from
the request to see the shorter dispatcher.

## Evidence for sharing a helper

The reading-time estimate cannot establish that two blocks perform the
same operation. In [get_block_order](index.html#9f5a91), `blocks` names
the accumulator in the first copy and the input in the second. Compare
their roles, operations and literals before suggesting one implementation.
In a scan of the 4,057 pinned definitions, 1,208 of 1,236 matching pairs
of branch endings consisted of a single return statement. Only three
pairs had at least three outer statements. Requiring control flow and a
temporary value initialized and read inside the range left this pair
alone. The evidence supports a narrow check for shared branch endings.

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

## A close call

The reviewer asks whether [README assembly](index.html#382772/caller)
benefits from separating lines 1073–1079. The helper takes `plugins`,
`root` and `sort`. It loads repository data, handles the empty case
and produces the formatted table section. Its name should signal that
it can download files. The gain is a caller that shows the header, table
section and footer at the same level.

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

These are the default **Leave alone** marks. The reviewer was tentative
about `event_filter`, `get_start`, `get_value_from_children` and [this main function](index.html#342e30).
In [_get_all_intersphinx_roots](index.html#a96ff5), the exception
handler returns from the function. Preserving that exit across a helper
call would complicate the caller. This is a browsing preference.
It does not suppress lint findings or change study votes.

[event_filter](index.html#66a76d) · [setup](index.html#496f1f) ·
[search_selection](index.html#c28f0d) · [get_start](index.html#e3e62e) ·
[_main](index.html#c36b99) · [_text_to_tree](index.html#46df06) ·
[Raises._make_lines](index.html#d72dbf) ·
[Sequence._get_range_point](index.html#28bb85) ·
[do_pickrun_motion](index.html#ae46e1) · [_build_palette](index.html#028444) ·
[_get_reader_header](index.html#1d78fb) · [load_library](index.html#0119d6) ·
[Directive._get_code](index.html#2c3703) · [tree-sitter-mel main](index.html#915d42) ·
[get_value_from_children](index.html#40cf39) · [add_from_internet_build](index.html#2b95cc) ·
[_input_summary](index.html#a48786) · [Sequence.get_range_items](index.html#cad394) ·
[show_page](index.html#138b70) · [ContextParser.is_valid](index.html#28c548) ·
[get_nearest_call](index.html#55e96c) ·
[_BaseSelector.move_to_selector](index.html#54c74f) · [_numbers](index.html#110771) ·
[generic_iadd](index.html#682550) · [iter_all_page_signatures](index.html#8c5ffe) ·
[main](index.html#342e30) · [_selection](index.html#1853fc) ·
[_get_all_intersphinx_roots](index.html#a96ff5) · [which](index.html#89e7fb) ·
[_get_github_table_rows](index.html#da9d49)
