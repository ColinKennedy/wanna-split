# Recovering boundaries after inlining

wanna-split now finds 47 of 75 original boundaries in the 37 recovery cases. It found
10 before. It also disturbs more functions that already read well, and that is
the next thing to improve. Of the 48 clear boundaries it still misses 7, and
[blind readers](#what-blind-readers-chose) agree with the author on all of
those. The [TODO](../../documentation/plans/recovery_todo.md) lists them.

A boundary here is not an opinion. Someone wrote a helper, the
[inliner](../inline.py) pasted its body into the caller, and wanna-split has to point
at exactly those lines. The [design](../../documentation/designs/self_evaluation.md#2-does-wanna-split-find-the-boundaries-of-readable-functions)
explains the cases and how to run them.

## Results

"Before" is commit `f3e8b9b`. "Now" joins two planners that were just merged.
"`master` alone" is one of them, the recognizers without evidence. Each
recognizer knows one kind of operation. Evidence weighs many small facts about
a range, such as how many inputs it needs.

| Recovery cases | Before | `master` alone | Now |
| --- | ---: | ---: | ---: |
| Cases with every boundary right and nothing extra | 6 of 37 | 6 of 37 | 16 of 37 |
| Boundaries found | 10 of 75 | 16 of 75 | 47 of 75 |
| Clear boundaries found | 9 of 48 | 12 of 48 | 41 of 48 |
| Suggestions that match the author | 53% | 40% | 77% |
| Readable callers that get a suggestion | 8 of 37 | 12 of 37 | 9 of 37 |

These cases informed the rules. The next table counts functions from modules
that did not. They come from the standard library, Rez, installed packages and
`rez_developer_packages`.

| Unfamiliar functions | Before | `master` alone | Now |
| --- | ---: | ---: | ---: |
| Functions with every boundary right and nothing extra | 59 of 1,220 | 65 of 1,220 | 120 of 1,220 |
| Boundaries found | 90 of 1,536 | 98 of 1,536 | 247 of 1,536 |
| Suggestions that match the author | 18% | 18% | 27% |
| Readable callers that get a suggestion | 209 of 1,220 | 220 of 1,220 | 302 of 1,220 |

**The gains carry over to other code, but wanna-split does much worse there.** It finds
16% of these boundaries and 63% of those in the cases.

The version before the merge found 306 of the 1,536 boundaries, and 29% of its
suggestions matched the author. The merged version gives up some of that because
short functions stay alone. In return it disturbs 302 readable callers instead
of 371.

Nine versions before the merge were measured on these functions too. One of
those results sent a rule back to the functions used for tuning, where a milder
form replaced it.

Two samples from the [gallery](colin-kennedy/index.html) compare the merged
version with `master`.

| Gallery samples | `master` alone | Now |
| --- | ---: | ---: |
| [Blind sample](colin-kennedy/detection.md): functions to split that get a suggestion | 10 of 39 | 18 of 39 |
| Blind sample: clear functions that get a suggestion | 4 of 42 | 4 of 42 |
| [Rematch](colin-kennedy/rematch.md): inlined regions matched exactly | 22 of 53 | 22 of 53 |

In the blind sample, two readers agreed on what to split and what to leave
alone. A suggestion counts even if its lines differ from theirs. **The result
may flatter wanna-split.** These numbers were visible while two size limits were chosen,
one for short functions and one for ranges that hold most of a function.

### What it costs

- **More readable functions are flagged.** In the cases it is 9 of 37 instead of
  8, though `master` alone flags 12. In the unfamiliar functions it is 302 of
  1,220 instead of 209.
- **More suggestions are wrong.** In the cases, 14 differ from the author's
  boundaries. It was 10 until the newer recognizers of `master` joined, and all
  four extra ones come from recognizers. In the unfamiliar functions, 679
  differ.
- **Some reviewed answers change.** `master` gives all 127 reviewed answers in
  the gallery, and the merged version gives 121. Three of the others have other
  lines. The other three get a suggestion although the
  [review plan](../../documentation/plans/choosing_splits.md#generalization-beyond-the-first-gallery)
  lists them under "leave alone". In two of those, `08340b` and `0c4f49`, both
  blind readers wanted a split. The
  [TODO](../../documentation/plans/recovery_todo.md#reviewed-gallery-answers-that-differ)
  lists all six, along with a function that keeps its lines but hides one more
  name.

### Are the suggestions safe?

All 101 suggestions in the recovery cases ran with the same behavior as before.
Of 1,882 suggestions in other code, 4 once moved a call with `stacklevel`. That
setting counts callers, so a warning would have pointed at the wrong line. A new
rule prevents this for both planners, and all 1,841 current ones are fine.
The check of other code runs nothing. It
cannot see two names for one object, or an object that cleans up when its last
name disappears.

## What was wrong

- **Whole functions were skipped.** One `with`, lambda, generator or nested
  function silenced everything around it. This hid 21 of the 31 cases with a
  miss. Now only the ranges that such code ties down stay.
- **A range could not end the function.** Its caller can return the result of
  the helper, so these ranges can move now.
- **Effects did not count as a result.** A helper that writes a file or fills
  a list is a real operation, and wanna-split can suggest it now.
- **Reused names hid nothing.** Two helpers that both use `path` no longer
  spoil each other.
- **The first good shape won.** wanna-split matched a few known shapes. A recognizer
  that is sure still goes first. Otherwise all ranges now compete on
  [evidence](../../documentation/designs/splits.md#the-best-choice) weighted by
  about 2,000 functions that people had already split. A range that a recognizer
  only finds plausible fills the gaps.
- **Evidence alone split short functions.** In a function with fewer than 17
  statements, the recognizers now decide alone. A range with over 85% of the
  lines needs a recognizer that finds an overlapping range plausible.
- **Lookups were hidden with their errors.** A plain lookup and its "not found"
  error now stay visible in the caller. That is why fewer readable callers are
  disturbed than with `master` alone.
- **Neighboring steps were joined.** One long range beat two helpers that hand
  over a single value. That counts against a range now.
- **Copies went unnoticed.** A block that a function spells out twice is a
  helper, even if it needs a small interface.
- **A reused name looked like a connection.** Two steps that both call a file
  `handler` share nothing.
- **A last step paid in full for ending the function.** One of 6 lines or more
  gets most of that back if it directly follows another suggested helper and
  needs nothing but the result of that helper.

## What was tried and dropped

The last four rows are from the merge. The numbers in all other rows are older
and describe evidence before the merge.

| Idea | Result |
| --- | --- |
| Only lifting the ban on `with`, lambdas and nested functions | Solved two more cases |
| A small neural network instead of a weighted sum | No better |
| Ten more facts, including repeated code | No gain |
| All pairs of facts, 900 in total | Worse. Six chosen pairs helped |
| A fourth input | Nothing new found on real functions, 36 more wrong suggestions |
| Teaching the weights from the recovery cases, counted ten times | Mostly noise. On cases it had not seen, it found 4 more clear boundaries with 5 more wrong suggestions and 3 more disturbed callers. On other code it made 226 more wrong suggestions. Another 5 clear boundaries were only found by cases that it had learned from |
| Looking again after carrying out the first suggestions | 7 more right, 55 more wrong |
| Counting the words that appear only inside a range | A trade. On the functions used for tuning, it found 552 instead of 541 and disturbed 323 callers instead of 392. On the cases, it lost 6 of 32 clear boundaries on evidence alone |
| Fitting on all ranges of all functions together | No better than comparing within a function |
| Preferring the range that hides more | No better |
| A lower bar for the second suggestion in a function | About six more wrong for each one more right |
| Preferring a range if no larger one gives the same result | Found more in real functions (553 instead of 520) but fewer clear boundaries (27 instead of 32), so it is gone |
| Suggesting plain sequences of calls | Found 6 more of the 2,529 real boundaries but disturbed `levels`, which already reads well |
| Making up for the long helpers and those with many inputs that the training functions lack | No gain |
| Teaching the weights from 180 functions that blind readers marked | Within chance. On marks it had not seen, the best of seven mixes found 51 of 191 instead of 46, with 92 wrong suggestions instead of 90 |
| Judging a whole plan by what it leaves in the caller | Worse. With about 550 wrong suggestions, it found 423 boundaries instead of 436 |
| Small decision trees instead of a weighted sum | Slightly better at most: 527 found and 745 wrong instead of 519 and 798 |
| Dividing a suggested range that holds two complete steps | No gain. The strict versions changed almost nothing and the loose ones lost up to 13 boundaries |
| More functions to learn from | Little to expect. Half of them teach nearly as much as all: 527 and 535 found in two draws instead of 541 |
| The same credit for every last step of 6 lines | About 20 more wrong suggestions on the functions used for tuning. Asking for a step that needs only the result before it finds the same clear boundary with 3 more |
| The same credit for a last step of 14 lines that needs other values too | No case needs it, and it brought 8 more wrong suggestions |
| A fourth input for long steps with one result | Nothing gained |
| Two neighbors that support each other if one uses what the other makes | More wrong suggestions at every strength and no clear boundary gained |
| Forgiving the names that a step shares with a suggested step before it | More wrong suggestions, and it lost up to four clear boundaries |
| Refusing a range that fills two collections in turn | 3 more right and 15 fewer wrong of about 1,180, but no case needs it. `links` is a helper like that |
| Knowing if a range is in a loop, a `try` or an `if` | 7 more right on the functions used for tuning, but it lost two clear boundaries |
| Recognizing a step that collects problems and raises them | Finds the last helper of `import-mover`, but it learned that from a single range |
| Learning from blank lines where a step ends, in 171,240 gaps between statements | It ranks a real blank line above another gap 82.5% of the time in new files, but adds nothing to the facts that wanna-split has. At the usual bar, every version lost a clear boundary |
| Learning from helpers that hold a nested function or a lambda, which the training functions leave out | No gain, and it lost two clear boundaries. Only 49 functions have such a helper, and authors chose 9 of the 483 ranges that hold a nested function |
| Learning what a whole function body looks like next to a random slice, words included, from 5,297 other files | It picks the real body 83% of the time in new files. For wanna-split it means 549 found and 922 wrong instead of 542 and 914, and one clear boundary lost |
| Teaching the weights from the reviewed gallery answers, counted 3, 10 or 30 times | Worse. It kept 120, 117 and 115 of the 127 answers instead of 121 |
| Letting a plausible range replace the evidence-backed range that it contains or that contains it | Lost 10 clear boundaries |
| The same, but only if both end on the same line | One more reviewed answer kept, but `github-pull-request` 29–41 was lost, which is clear |
| Using plausible ranges before evidence | Lost 16 clear boundaries |

Together the older rows say that the limit is what wanna-split looks at, not how it adds
that up or how many examples it has seen.

## What blind readers chose

Three Claude agents marked the helpers they would extract from the 37 cases.
They saw the inlined code without the answers. A boundary counted as confirmed
if two of them picked exactly the author's lines. That rule was set before they
answered.

| | Boundaries found, of 75 | Suggestions that match the author |
| --- | ---: | ---: |
| Readers | 45, 50 and 50 | 59%, 68% and 67% |
| wanna-split | 47 | 77% |

**The readers were not fully blind.** Asked afterward, all three remembered how
some of the Rez functions had been split. They also guessed at helpers from
traces of the inlining, such as `directory = install`, and from helper names
elsewhere in the file. The last row leaves out every function that any of the
three remembered or guessed at.

| Clear boundaries | Found by wanna-split | Missed by wanna-split |
| --- | ---: | ---: |
| All | 41 | 7 |
| Confirmed | 30 | 7 |
| Confirmed, and no reader remembered the original or used traces or names | 10 | 1 |

The miss with the cleanest support is in `duplicate-requires`. Two more misses
used to count as clear, in `package-help` and `pip-install`. No reader picked
either. In `package-help` all three chose lines 20–29, exactly like wanna-split. In
`pip-install` all three chose 18–23. So both lost the label.

Five more agents marked 180 of the functions used for tuning, one agent each. In
the 130 with an inlined helper, they picked 113 of the authors' 179 boundaries
and wanna-split picked 39 before the merge, even though it learned from them. One agent
remembered many of the originals, but the gap is the same without that batch.
Readers understand what the code is about, and wanna-split only sees how values flow.

## Every boundary

"Clear" marks the boundaries judged to leave no room for taste. A test protects
each one that is found.

| Case | Helper | Lines | Clear | Before | Now | Why it is missed |
| --- | --- | --- | --- | --- | --- | --- |
| `absolute-imports` | `_make_absolute` | 8–17 | yes | found | **found** |  |
| `archive` | `_get_tar_path` | 2–6 | yes | found | **found** |  |
|  | `_copy` | 11–17 | yes | found | **found** |  |
| `batch-report` | `__gather_package_data` | 2–13 |  | missed | missed | gives back four values |
|  | `_print_ignored` | 16–22 |  | missed | **found** |  |
|  | `_print_skips` | 24–34 |  | missed | missed | evidence too weak: two inputs, no result |
|  | `_print_invalids` | 36–46 |  | missed | missed | evidence too weak: two inputs, no result |
|  | `_print_missing` | 48–58 |  | missed | missed | evidence too weak: two inputs, no result |
| `bump-results` | `_run_test` | 11–13 |  | missed | missed | hides no name of its own |
|  | `_run_test 2` | 29–31 |  | missed | missed | sets its result in a `with` that could hide an error |
| `cache-daemon` | `_init_logging` | 4–28 | yes | missed | **found** |  |
|  | `_run_caching_step` | 32–87 | yes | missed | **found** |  |
| `cached-root` | `_get_cached_root` | 4–39 | yes | missed | **found** |  |
| `command-branch` | `_get_pull_request_body` | 14–16 |  | missed | missed | nothing reads the result of its first line |
|  | `_get_unique_branch` | 25–37 | yes | missed | **found** |  |
| `comments` | `_get_inline_comment` | 7–26 | yes | found | **found** |  |
| `cycles` | `_cycled_detail_from_graph` | 4–22 | yes | missed | **found** |  |
|  | `_conflicted_detail_from_graph` | 25–43 | yes | missed | **found** |  |
| `dependencies` | `get_imported_namespaces` | 8–24 | yes | missed | **found** |  |
|  | `_get_source_paths` | 25–42 | yes | missed | **found** |  |
| `dependency-tree` | `_get_package` | 3–8 |  | missed | missed | hides no name |
| `dist-dependencies` | `convert_requirement` | 14–45 | yes | missed | **found** |  |
| `domain-states` | `_get_domains` | 4–6 |  | missed | missed | hides one name in three lines |
|  | `_get_first_layer` | 8–17 | yes | missed | **found** |  |
|  | `_make_states` | 19–32 | yes | missed | **found** |  |
| `duplicate-requires` | `_get_duplicates` | 8–10 | yes | found | **found** |  |
|  | `_get_duplicates_message` | 13–24 | yes | missed | missed | evidence too weak: three inputs, it ends a function |
| `eggs` | `_resolve_rez_path` | 8–28 | yes | found | **found** |  |
| `github-pull-request` | `_get_github_url_data` | 8–16 | yes | missed | **found** |  |
|  | `_convert_to_github_user_names` | 18–28 | yes | missed | **found** |  |
|  | `_get_reviewers` | 29–41 | yes | missed | **found** |  |
| `help` | `_get_list_root` | 5–10 |  | missed | **found** |  |
|  | `_get_inner_list_entries` | 12–19 | yes | missed | **found** |  |
|  | `_get_str_root` | 20–25 |  | missed | **found** |  |
| `ignored-packages` | `_resolve_arguments` | 2–21 |  | missed | missed | gives back three values |
|  | `_split_the_ignored_packages` | 31–41 | yes | missed | **found** |  |
| `import-mover` | `_parse_arguments` | 2–9 | yes | missed | **found** |  |
|  | `_expand` | 12–22 | yes | missed | **found** |  |
|  | `_expand 2` | 23–33 | yes | missed | **found** |  |
|  | `_make_absolute` | 34–39 | yes | missed | **found** |  |
|  | `_check_namespaces` | 47–66 | yes | missed | missed | evidence too weak: three inputs, no result |
| `insert-attribute` | `_find_nearest_node_index` | 7–21 | yes | missed | **found** |  |
|  | `_adjust_prefix` | 27–37 | yes | missed | missed | evidence too weak: two inputs, no result |
| `intersphinx-mapping` | `_replace_inline` | 7–15 | yes | missed | **found** |  |
|  | `_append_to_end` | 17–24 | yes | missed | **found** |  |
| `levels` | `_get_context` | 2–4 |  | found | **found** |  |
|  | `_get_query_type` | 5–12 | yes | found | **found** |  |
| `links` | `find_intersphinx_links` | 5–21 | yes | found | **found** |  |
| `package-help` | `_resolve_matches` | 11–19 | yes | missed | **found** |  |
|  | `get_nearest_external_rez_package` | 21–27 |  | missed | missed | qualifies, but a range that includes more wins |
| `phase-finalise` | `_get_minimal_graph` | 5–23 | yes | missed | **found** |  |
|  | `_get_dependency_order` | 39–59 | yes | missed | missed | the line before only prepares it, so a range from there wins |
| `pip-install` | `_validate_tar_location` | 2–9 |  | missed | missed | ends by storing a value on its argument, which looks like no result |
|  | `_parse_rez_pip_arguments` | 20–23 |  | missed | missed | evidence too weak: little to hide |
|  | `_get_install_context` | 24–27 |  | missed | missed | hides no name of its own |
|  | `_pip_install` | 29–33 |  | missed | missed | sets its result in a `with` that could hide an error |
| `pip-options` | `_add_installer_arguments` | 9–18 |  | missed | **found** |  |
|  | `_add_build_from_source_arguments` | 19–21 |  | missed | **found** |  |
| `plugins` | `_is_private` | 5–9 |  | missed | missed | evidence too weak: little to hide |
|  | `_has_checker_interface` | 12–18 | yes | missed | **found** |  |
|  | `_has_context_interface` | 23–29 | yes | missed | **found** |  |
| `publish-message` | `set_pika_log_level` | 6–8 |  | missed | missed | hides one name in three lines |
|  | `parse_host_and_port` | 12–17 | yes | missed | missed | evidence too weak: two results |
| `remove-comma` | `_get_parents_up_to_import_from` | 17–25 | yes | missed | **found** |  |
| `repository-url` | `get_repository` | 10–19 | yes | missed | **found** |  |
|  | `get_repository_url_from_repository` | 20–25 | yes | missed | **found** |  |
| `shared-namespaces` | `_make_shared_namespace` | 8–16 |  | missed | missed | evidence too weak: two inputs |
|  | `_run_command` | 18–27 |  | missed | missed | needs five inputs |
| `swap-packages` | `_remove_deprecated_packages` | 7–18 | yes | missed | missed | evidence too weak: three inputs, no result |
|  | `_add_new_requirement_packages` | 19–38 |  | missed | missed | needs four inputs |
| `symlinks` | `make_symlinks` | 5–15 | yes | found | **found** |  |
| `test-request` | `_expand_requirements` | 6–13 |  | missed | missed | evidence too weak: two inputs |
| `timestamps` | `_calc_first_after` | 7–22 | yes | missed | **found** |  |
| `version-bump` | `_bump_version` | 10–34 | yes | missed | missed | needs four inputs |
|  | `_write_package_to_disk` | 35–50 | yes | missed | **found** |  |

Some misses are close. In `phase-finalise` wanna-split starts one line earlier, at a
list that only the helper reads. All three readers started where the author
did, but all three also remembered the original. In `package-help` wanna-split takes
the `if` around the helper along, and so did every reader.

## Recommendation

Work on silence before finding more. The planner's
[own goal](../../documentation/plans/choosing_splits.md#decisions-and-open-questions)
is to prefer precision, and one in four readable callers in other code still
gets a suggestion.

1. Try a higher bar for evidence first. It is one number in
   [`fit_evidence.py`](../fit_evidence.py). Before the merge, going from -0.7 to
   -0.45 lost 4% of the found boundaries on the functions used for tuning and
   disturbed 16% fewer callers.
2. Then stop suggesting a range only because it looks plausible. Before the
   merge, known shapes without evidence matched an author about one time in ten.
   Older tests require some of them, so this needs a decision about those tests.
3. Consider the words that a range uses. Of everything tried, only this made
   wanna-split quieter without finding less in other code. It costs clear boundaries in
   the cases, so it needs a decision about which of the two matters more.
4. Do not add more facts about the flow of values, a more flexible model or
   more functions to learn from. They stopped helping. Finding the 7 clear
   boundaries that are left needs a view of what the code is about.

Test the first two with an editor. Whether a suggestion that differs from the
author's does any harm is a question that this comparison cannot answer.
