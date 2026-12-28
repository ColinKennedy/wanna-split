# wanna-split on 40 fresh Python functions

[Compare the code blind](holdout.html) or start with the first
[wanna-split win](holdout.html#rez-move-options/revealed) and
[wanna-split loss](holdout.html#rez-expand-paths/revealed). The viewer includes
the starting source, the full edits and both judges' explanations.

The sample contains 20 [Rez developer functions](../holdout/rez/sample.json)
and 20 [CPython functions](../holdout/stdlib/README.md), each taken from
its source without inlining. Selection preceded all analyzer runs on these
functions. The [protocol](../holdout/protocol.md) specifies one default
Review plan, a fresh Haiku edit per arm and two independent Sonnet
judgments in reverse orders using the same [rubric](../judge-v2.md).

| Sample | Functions | No suggestion | Both edits invalid | Scored | wanna-split wins | Unaided wins | Ties |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Rez developer packages | 20 | 13 | 1 | 6 | 3 | 2 | 1 |
| CPython standard library | 20 | 16 | 0 | 4 | 3 | 1 | 0 |
| Total | 40 | 29 | 1 | 10 | 6 | 3 | 1 |

wanna-split offers advice on 11 of 40 functions. Both edits of
[`split_path_asunder`](holdout.html#rez-path-parts) omit the function
definition and fail to parse. They receive no vote. The remaining pairs
pass 107 scenarios per arm in total. The [Rez](../holdout/rez/checks.py)
and [standard library](../holdout/stdlib/checks.py) checks cover examples
of inputs, exceptions, state and call order. They cannot establish
equivalence for every input.

| Reading task | wanna-split wins | Unaided wins | Ties | Different votes |
| --- | ---: | ---: | ---: | ---: |
| Overall | 6 | 3 | 1 | 0 |
| Following the caller | 5 | 3 | 1 | 1 |
| Changing a rule | 1 | 1 | 5 | 3 |

## First win and loss in sample order

The guided `parse_arguments` caller names path expansion and type validation.
wanna-split suggests the path range. Haiku also extracts validation on its own.

![Unaided and guided argument parsing](holdout-win.png)

Both `expand_paths` rewrites extract file discovery. The unaided rewrite
also puts the two fallback checks and path joining inside
`_resolve_relative_path`. wanna-split recommends only discovery.

![Unaided and guided path expansion](holdout-loss.png)

## Which gains actually involve extraction?

Three wins involve a new helper that the unaided version lacks. In
[`parse_arguments`](holdout.html#rez-move-options/revealed) it hides
path accumulation. In
[`_guess_repository_from_symlinks`](holdout.html#rez-repository-guess/revealed)
it hides directory traversal. In
[`commonpath`](holdout.html#stdlib-common-path/revealed) it hides prefix
comparison, although the names `shortest` and `longest` misdescribe the
lexicographic order. Both implementation votes favor the unaided code there.

The other three wins involve no extraction. The guided editor corrects a
return description in [`has_documentation`](holdout.html#rez-has-documentation/revealed),
reuses a computed score in [`get_close_matches`](holdout.html#stdlib-matches/revealed)
and simplifies the margin calculation in [`cleandoc`](holdout.html#stdlib-docstring/revealed).
The matcher rewrite calls `ratio()` once instead of twice on accepted
matches. The checks verify results and iteration, not that internal call count.

All three losses favor an extra operation in the unaided edit. Beyond the
relative-path example, the unaided editor isolates the node scan in
[`_find_nearest_node_index`](holdout.html#rez-nearest-node/revealed)
and groups path construction in [`urljoin`](holdout.html#stdlib-url-join/revealed).
Both edits leave [`get_replacement_indices`](holdout.html#rez-replacement-span/revealed)
inline, and both votes tie.

These functions were selected for variety and testability. Only ten
produce a passing pair, with one edit per condition. The sample supports
inspecting specific decisions. It gives little precision on likely gains
for other code. The [complete data](holdout.json) excludes account and
session metadata. The [alert follow-up](batching.md) is separate. Running
the updated planner on this sample produces the same 40 decisions and
editor prompts, including the abstentions.
