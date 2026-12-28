# Finding cohesive private helpers and testing the resulting callers

wanna-split is a Python linter. Its job is to show an editor where a private helper
could take ownership of a complete operation. A reader should be able to
describe the main steps, their order and the result with the helpers closed.
Opening a helper should explain one of those steps.

The primary consumer is an AI coding agent. Keep the report legible for
people and include detailed evidence where it helps the editor. wanna-split never
edits source, generates helper names, invokes a model or applies fixes.
The separate evaluation command below asks Claude to produce experimental
rewrites in a fresh directory.

The [self-evaluation design](../designs/self_evaluation.md) describes the
runnable tests, current results and the distinction between recovering a
boundary and improving the rewrite.

The [source preview plan](source_preview.md) shows how to put the full
proposed block beside its file, line range and recommendation.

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
filter independent of whether wanna-split reports a recommendation. The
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
newlines. wanna-split finds this boundary when the three inputs have bindings
outside the earlier file read. A context manager can suppress exceptions,
so do not assume an input written inside its suite is always available
afterward. Keep this recommendation available for reader review.

### Generalization beyond the first gallery

Use [fresh projects](../../experiments/results/colin-kennedy/index.html?set=fresh)
to check whether changes motivated by the original examples improve other
code. Keep the 36 functions selected without seeing any recommendations
separate from the 12 additional flagged examples. Freeze the reader votes
and first plans. Once a sample informs a rule, use new projects to test
whether that rule transfers. Count the functions where the plan changes
and inspect the actual boundaries, including changes to readable code.

Mark the four quiet examples in **Start here** as **Leave alone** for browsing.
They are [Click's progress generator](../../experiments/results/colin-kennedy/index.html?set=fresh#1a29ee),
[HTTPX host patterns](../../experiments/results/colin-kennedy/index.html?set=fresh#0ca5e3),
[Click's stream handling](../../experiments/results/colin-kennedy/index.html?set=fresh#113a2f)
and [Rich's progress update](../../experiments/results/colin-kennedy/index.html?set=fresh#002d1f).
Keep the render, yield and update order visible in the generator. Preserve
the accepted atomic file split as a positive example for future experiments.
Direct links and blind review must still show all four. Do not automatically
mark future quiet cases or change analyzer behavior based on a browser mark.
Also mark [the packaging metadata validator](../../experiments/results/colin-kennedy/index.html?set=fresh#008906).
The reviewer uses `lv` for **Leave alone**.
- [Text.extend_style](../../experiments/results/colin-kennedy/index.html?set=fresh#001d76)
- [create_ssl_context](../../experiments/results/colin-kennedy/index.html?set=fresh#2284f1)
- [ProgressBar.render_progress](../../experiments/results/colin-kennedy/index.html?set=fresh#0c4f49)
- [emit](../../experiments/results/colin-kennedy/index.html?set=fresh#0ef35a)
- [Parameter.__init__](../../experiments/results/colin-kennedy/index.html?set=fresh#0ac6cf)
- [_show_fixtures_per_test](../../experiments/results/colin-kennedy/index.html?set=fresh#0b86ad)
- [BaseClient.__init__](../../experiments/results/colin-kennedy/index.html?set=fresh#0b8d35)
- [_normalize_extras](../../experiments/results/colin-kennedy/index.html?set=fresh#062c0c)
- [filter_by_ranges](../../experiments/results/colin-kennedy/index.html?set=fresh#07857c)
- [Parser.parse_flow_mapping_key](../../experiments/results/colin-kennedy/index.html?set=fresh#08340b)
- [Syntax._get_line_numbers_color](../../experiments/results/colin-kennedy/index.html?set=fresh#025574)
- [_detect_not_equal](../../experiments/results/colin-kennedy/index.html?set=fresh#02dabc)
- [Client._send_single_request](../../experiments/results/colin-kennedy/index.html?set=fresh#035295)
- [put](../../experiments/results/colin-kennedy/index.html?set=fresh#03bb3e)
- [PytestPluginManager.parse_hookimpl_opts](../../experiments/results/colin-kennedy/index.html?set=fresh#04343b)
- [Group.command](../../experiments/results/colin-kennedy/index.html?set=fresh#04bac2)
- [VersionRange._build](../../experiments/results/colin-kennedy/index.html?set=fresh#009c55)
- [Scanner.scan_flow_scalar_breaks](../../experiments/results/colin-kennedy/index.html?set=fresh#00d466)
- [IdMaker._idval_from_function](../../experiments/results/colin-kennedy/index.html?set=fresh#013a17)

### Fresh boundaries to compare

Keep the manual proposals and illustrative callers distinct from the live
plans and the blind source reviews.

- [PyYAML reduction](../../experiments/results/colin-kennedy/index.html?set=fresh#18c310/idea-caller).
  The reviewer agrees with both readers on 313–330. Recognize the five
  normalized fields as one result because they come from a single unpack.
  A helper takes just `data`. Preserve the dispatch order, padding, defaults
  and the order of consuming iterators. This exception needs stronger
  evidence than five unrelated outputs in the same span.
- [macOS platform tags](../../experiments/results/colin-kennedy/index.html?set=fresh#091177/idea-caller).
  Extract the **bodies** of all three conditions. Leave each decision
  visible. Lines 729–751 fill the missing version and architecture together.
  Lines 756–761 and 766–791, including their leading explanations, produce
  lazy sequences with `yield from`. Keep the pre-11 compatibility tags
  within the last branch. Require that iteration order, partial consumption,
  errors and the timing of the platform probe are preserved. Test generator
  delegation separately from helpers that return a value.
- [PyYAML tag URI scanning](../../experiments/results/colin-kennedy/index.html?set=fresh#0c4ec2/idea-caller).
  The proposed loop and setup at 1375–1387 expose `chunks`, `length` and
  `ch`. Extend through 1391 to make the scanner responsible for flushing
  the final prefix. Return the chunks and the character already read for
  the error message. Keep the cursor movement and number of peeks identical.
- [Rich full justification](../../experiments/results/colin-kennedy/index.html?set=fresh#056702/idea-caller).
  Prefer a free function that returns the finished line to a method that
  updates the collection. Try 134–153 plus the right side of 154. Returning
  tokens alone leaves the join visible. Pass `line`, `width`, `console`
  and the locally imported `Text` to preserve import timing. Keep the final
  line guard and each indexed write in the loop. A later error must leave
  preceding writes intact. Compare with moving the whole 131–154 loop.
- [Rich renderable collection](../../experiments/results/colin-kennedy/index.html?set=fresh#056d78/idea-caller).
  Try 1532–1538 as a free function that selects an append callback from
  `_append` and `justify`. The returned closure captures stable bindings.
  Treat this case separately from moving a nested function whose uses all
  stay in the helper. Try 1577–1581 as a method applying the console style
  after the last text flush. Keep the lazy imports, dispatch, flushes and
  appends in order. Both readers would rename `check_text` to `flush_text`.
- [PyYAML mapping entries](../../experiments/results/colin-kennedy/index.html?set=fresh#406653).
  Consider moving 127–135 along with the existing 118–124 suggestion as
  **two** helpers. The loop consumes entries into an already anchored node.
  A method takes only `node`, hides `item_key` and `item_value` and leaves
  the end event in the caller. Keep the comments when assessing the split.
  Following the inactive duplicate-key check and old assignment costs the
  reader effort. A short explanation of why an operation is ordered a
  certain way can also make it easier to follow. Avoid a blanket bonus for
  comment count.
- [HTTPX URL arguments](../../experiments/results/colin-kennedy/index.html?set=fresh#099a1a).
  Try 78–114 including the guard, or 79–114 with it visible. The helper
  should own the type table, validation, decoding and query normalization.
  Pass the original dictionary positionally and show its mutation. Expanding
  `**kwargs` at the call would change which dictionary receives the writes.
  Compare this with the three inputs for just the error text at 100–102.
- [Click atomic writes](../../experiments/results/colin-kennedy/index.html?set=fresh#113a2f).
  The reviewer agrees with both readers on 409–441, including the leading
  explanation on 405–408. The narrower retry loop at 422–438 needs
  `filename`, `flags`, `perm` and two local imports. The entire operation receives
  `filename` and `binary` and returns the descriptor and path of the same
  temporary file. Retain the import timing, collision handling, Windows
  exception check and permission restoration. Never hoist filesystem calls
  out of the loop. Mode validation on 393–403 is a separate question.
- [PyYAML quoted output](../../experiments/results/colin-kennedy/index.html?set=fresh#12a9ff/idea-caller).
  The reviewer endorses both boundaries in a single plan. Move 946–957
  into a method writing one escaped character and 961–976 into a method
  writing a continuation and returning the updated `start` cursor. Preserve
  the predicates, the separate `start = end + 1`, column updates before
  encoding, indentation flags and leading-space escape.
- [Rich task timing](../../experiments/results/colin-kennedy/index.html?set=fresh#002d1f).
  Compare the suggested 1452–1466 with 1452–1460. Both receive `task`
  and `update_completed` on `self`. The first owns all timing details. The
  second leaves the separate transition to finished visible. It can happen
  without adding a positive sample. Keep both operations inside the lock and
  the optional refresh outside.
- [pytest status dispatch](../../experiments/results/colin-kennedy/index.html?set=fresh#0090f1).
  Try the bodies of both branches separately. Lines 370–395 compute the
  subtest status from `report` and `quiet`. A fallthrough must still yield
  `None`, just like the hook's final fallback. Lines 398–403 update a
  passing parent's outcome and explanation from `report` and `config`.
  Preserve the order of lookups, the mutation and the final `None`.
- [pytest call rewriting](../../experiments/results/colin-kennedy/index.html?set=fresh#01936a).
  The reviewer suggests moving 1146–1162. Include 1144–1145 and their
  comment so only `call` crosses into the method. Return both `new_call`
  and `expl`, following the convention used by `visit_operand`. Keep the
  positional and keyword visits in order and preserve every remaining
  operand slice. Assigning the result and formatting the outer explanation
  stay in the caller.
- Check [Click's definition lists](../../experiments/results/colin-kennedy/index.html?set=fresh#5cee8d)
  and [Rich's terminal size](../../experiments/results/colin-kennedy/index.html?set=fresh#09992e)
  separately. A missing range and a good range ranked third need different
  changes. Agreement on the need for a split alone does not establish that
  a plan helps.

### Batch 2 review

Use the [eight-project sample](../../experiments/results/colin-kennedy/index.html?set=second)
to test whether those preferences transfer. Separate the 48 functions
selected in advance, the 16 extra flagged functions and the two changes
between builds. Keep predictions separate from the reviewer's decisions,
the two blind source reads and the current analyzer.

#### Adjustments to the first plans

The reviewer examined [all 21 initial recommendations](../../experiments/results/colin-kennedy/feedback.md#batch-2-decisions)
and agreed with every unmentioned first plan. Keep those judgments tied to
the original boundaries. Inspect the three comments separately.

- [Minimum branching](../../experiments/results/colin-kennedy/index.html?set=second#049a09).
  Keep 667–678. The reviewer identified duplicate operations at 687–689
  and 691–693. Each updates every edge and then clears the same graph's
  cache. Call one helper first on `G` and then on `B`. A free helper also
  needs `attr`, `default`, `max_weight` and `shift`. A nested helper could
  capture those bindings. Do not lift the cache clear out of either call.
- [Flask template diagnostics](../../experiments/results/colin-kennedy/index.html?set=second#11f63b).
  The reviewer rejects moving 136–177. The public function would do little
  beyond joining and logging the completed report. Keep the attempt loop
  visible. Leave the function without a recommendation unless a smaller
  helper has a clear purpose of its own.
- [Poetry project content](../../experiments/results/colin-kennedy/index.html?set=second#18ac49).
  Preserve 199–210. The reviewer asks for other opportunities above it.
  Group project metadata at 141–176 and optional packaging at 178–196.
  Inside the first stage, return the validated author from 145–153,
  leaving the actual list append in the caller after a successful return.
  Preserve the second attribute access in the failure message, missing-key
  deletion and when each dependency is converted.

#### Keep the recommended splits

The reviewer endorses the other five first plans in **Start here**, in
addition to keeping the build-system operation above.

- [Module flow and root cost](../../experiments/results/colin-kennedy/index.html?set=second#509382).
  Keep 729–741 together and isolate 744–746 as well.
- [Font collection reads](../../experiments/results/colin-kennedy/index.html?set=second#0181d9).
  Keep the four checked reads, with the version decisions and unpacking visible.
- [Index offsets](../../experiments/results/colin-kennedy/index.html?set=second#006e82).
  Keep 422–429. An explicit empty case can justify a short caller when the
  other branch owns the position arithmetic.
- [App discovery](../../experiments/results/colin-kennedy/index.html?set=second#0834df).
  Keep the factory, explicit import and default search at 340–356 together.
- [Named tuple schema](../../experiments/results/colin-kennedy/index.html?set=second#0a0a4a).
  Keep 2039–2047. The caller appends one complete field schema and updates
  the required count.

#### Recommended splits in the 45 functions with no initial recommendation

The reviewer accepted [15 proposals](../../experiments/results/colin-kennedy/index.html?set=second&review=missed)
and [seven close calls](../../experiments/results/colin-kennedy/index.html?set=second&review=close).
Keep the following boundaries in the first plan. The two adjustments
are the extra initialization pass in `merge` and the full bump branch in
`VersionCommand.handle`. Names in the caller previews illustrate the
operation. The analyzer infers the data flow without naming the helper.

| Caller | Lines | What the helper owns |
| --- | --- | --- |
| [StatisticsControlPen._update](../../experiments/results/colin-kennedy/index.html?set=second#0039fc/caller) | 142–150 | Compute the area and preserve both reads of the contour starts. Assign the property in the caller. |
| [merge](../../experiments/results/colin-kennedy/index.html?set=second#0074cd/caller) | 381–390, 393–419 | Initialize records, then fill padded records. The caller publishes the list first and updates the count between passes. |
| [Column._make_proxy](../../experiments/results/colin-kennedy/index.html?set=second#00b0e1/caller) | 2932–2942 | Resolve all columns before copying the foreign keys. |
| [is_d_separator](../../experiments/results/colin-kennedy/index.html?set=second#018693/caller) | 276–294 | Normalize and cross-check three node sets before the search. |
| [_find_partition](../../experiments/results/colin-kennedy/index.html?set=second#030a09/caller) | 398–406 | Return a checked cell before changing the partition. |
| [rooted_tree_isomorphism](../../experiments/results/colin-kennedy/index.html?set=second#039cb6/caller) | 134–175 | One traversal produces labels and ordered children. |
| [pipe](../../experiments/results/colin-kennedy/index.html?set=second#0668a1/caller) | 3545–3562 | Annotate the selected converter in place. |
| [_Definitions.finalize_schema](../../experiments/results/colin-kennedy/index.html?set=second#086e1e/caller) | 2773–2807, 2809–2819 | Resolve references and then apply deferred discriminators. Both passes update shared schemas. |
| [VersionCommand.handle](../../experiments/results/colin-kennedy/index.html?set=second#0beea9/caller) | 56–77 | Increment and display the version, then honor the dry-run check. Inside this helper, 69–77 can handle the write. |
| [make_class](../../experiments/results/colin-kennedy/index.html?set=second#120a22/caller) | 3415–3435 | Prepare the field mapping and class body, preserving destructive reads in order. |
| [_make_repr_script](../../experiments/results/colin-kennedy/index.html?set=second#1f12fe/caller) | 1971–1993 | Build the expression and its formatter bindings together. |
| [Flask.create_url_adapter](../../experiments/results/colin-kennedy/index.html?set=second#29cab6/caller) | 528–554 | Handle the returning request branch, leaving the context choice visible. |
| [RequestEncodingMixin._encode_files](../../experiments/results/colin-kennedy/index.html?set=second#355074/caller) | 203–219, 221–248 | Append form values and files to the same list in two ordered calls. |
| [super_len](../../experiments/results/colin-kennedy/index.html?set=second#36cb4e/caller) | 176–199 | Probe the descriptor and return the length or the expected failure value. |
| [extract_zipped_paths](../../experiments/results/colin-kennedy/index.html?set=second#455f0e/caller) | 310–317, 327–334 | Find the archive and member together. Keep the fallback checks in the caller and cleanup with extraction. |
| [PSInterpreter.do_token](../../experiments/results/colin-kennedy/index.html?set=second#001c7d/caller) | 271–281 | Parse the final fallback using the original injected callables. |
| [buildVFStatTable](../../experiments/results/colin-kennedy/index.html?set=second#003784/caller) | 32–40 | Find a font or report its absence, then return its region. |
| [Builder.addAxisValueRecord](../../experiments/results/colin-kennedy/index.html?set=second#005f5a/caller) | 610–621 | Check for duplicates before the caller appends. |
| [fetchall_for_returning](../../experiments/results/colin-kennedy/index.html?set=second#007bce/caller) | 1172–1191 | Flatten the columns and transpose them to rows. |
| [_pydantic_create_model_callback](../../experiments/results/colin-kennedy/index.html?set=second#05aa54/caller) | 188–214 | Return a success flag and the base. A successful lookup may itself return `None`. |
| [HTTPRepository.calculate_sha256](../../experiments/results/colin-kennedy/index.html?set=second#0ac3c0/caller) | 521–529 | Update both digests in one pass, preserving the optional update. |
| [ShowCommand.display_package_tree](../../experiments/results/colin-kennedy/index.html?set=second#0d0e46/caller) | 548–581 | Select, order and draw the branches after the package heading. |

#### Leave alone in Batch 2

The reviewer marked 23 examples, including all five without a plan in
the initial **Start here** selection. Keep the marks on these examples
if the planner or list changes.

- [MySQLDialect_cymysql.is_disconnect](../../experiments/results/colin-kennedy/index.html?set=second#000ff4)
- [_ORMDMLState._get_orm_crud_kv_pairs](../../experiments/results/colin-kennedy/index.html?set=second#00250a)
- [registry._resolve_type_with_events](../../experiments/results/colin-kennedy/index.html?set=second#002a5e)
- [_SecretField.__get_pydantic_core_schema__](../../experiments/results/colin-kennedy/index.html?set=second#004a17)
- [PydanticModelTransformer.set_frozen](../../experiments/results/colin-kennedy/index.html?set=second#00b063)
- [download_file](../../experiments/results/colin-kennedy/index.html?set=second#00f8c7)
- [_find_path_start](../../experiments/results/colin-kennedy/index.html?set=second#018b2e)
- [generic_recursion_self_type](../../experiments/results/colin-kennedy/index.html?set=second#01d8f7)
- [GraphMLWriter.attr_type](../../experiments/results/colin-kennedy/index.html?set=second#02a2b3)
- [_ClassBuilder.build_class](../../experiments/results/colin-kennedy/index.html?set=second#039486)
- [UninstallPathSet._remove_files](../../experiments/results/colin-kennedy/index.html?set=second#06183f)
- [Flask.handle_exception](../../experiments/results/colin-kennedy/index.html?set=second#0d847a)
- [evolve](../../experiments/results/colin-kennedy/index.html?set=second#0e4635)
- [Blueprint.add_url_rule](../../experiments/results/colin-kennedy/index.html?set=second#101ea8)
- [Converter.__init__](../../experiments/results/colin-kennedy/index.html?set=second#1c63dd)
- [_init](../../experiments/results/colin-kennedy/index.html?set=second#1c87fe)
- [HTTPAdapter.build_response](../../experiments/results/colin-kennedy/index.html?set=second#1cc20b)
- [DefaultDialect.dbapi_version](../../experiments/results/colin-kennedy/index.html?set=second#000d1b)
- [VECTOR.__init__](../../experiments/results/colin-kennedy/index.html?set=second#3a9e53)
- [HTTPDigestAuth.handle_401](../../experiments/results/colin-kennedy/index.html?set=second#2744b0)
- [scoreBatch](../../experiments/results/colin-kennedy/index.html?set=second#000bbd)
- [SecureCookieSessionInterface.save_session](../../experiments/results/colin-kennedy/index.html?set=second#3aed3c)
- [_fista](../../experiments/results/colin-kennedy/index.html?set=second#01afb9)

## Decisions and open questions

- Prefer a free function when its inputs already identify the work. Keep
  the query separate from mutation when a helper can return a result and
  leave the existing assignment visible in the caller. Never turn an
  incremental update into a deferred batch. Verify evaluation order before
  splitting even the right side of an assignment.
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
| Huge clean suffix | Check whether the caller becomes a wrapper or loses a key decision, as in the [package bump example](../designs/wanna_split.md). |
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

Keep the [mechanical recovery cases](../designs/self_evaluation.md#2-does-wanna-split-find-the-boundaries-of-readable-functions)
separate from the [rematch pairs](../../experiments/results/colin-kennedy/rematch.md).
The first set still misses 28 of 75 helper ranges. Three of its 37
inlined callers have no plan and nine original callers get a suggestion.
The [report](../../experiments/results/recovery.md) gives the reason for
each miss, and the [TODO](recovery_todo.md) lists what to try next.
The rematch set has plans for all 19 inlined callers, with 22 of 53
manually marked ranges recovered. The suites share source material and
sometimes inline different helpers from the same function.

| What to check | Example | Review question |
| --- | --- | --- |
| A final log after a result | `test-request` | Does logging belong to the computation or the caller? |
| A context that can suppress failure | `bump-results` | Would a failed call leave a previous result in place? |
| A single checked lookup | `testenv` | Does a new helper hide enough beyond the existing call? |
| A nested declaration or multiple results | `version-bump`, `batch-report` | Are all captures, writes and results accounted for? |

For [the duplicate diagnostic](../../experiments/results/colin-kennedy/index.html?set=rematch#duplicates)
the user preferred a separate summary. wanna-split keeps the choice of phrasing
and summary construction together at 18–22. Do not join 28 with 30–31
across the constructor at 29. Moving the constructor into the return
changes both evaluation order and which exception the caller observes.
Keep this constraint even when another rewrite scores better.

Compare each change on the readable callers and a sample chosen before
running wanna-split. Assess the proposed lines separately from the decision to
flag the function. Preserve the distinction between a useful overlap and
an exact recovery.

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

The [inlining exercise](reading_time_and_splits.md) asks whether wanna-split can
recover recognizable steps after their bodies replace their calls. The
[control flow checks](returns_raises_and_codes.md) ask whether moving those
steps preserves behavior. Neither compares two plausible ways to organize
the same source.

The Claude session `wanna-split` reports a separate comparison of 425 files with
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
how often an editor improves code after receiving wanna-split output. The six cases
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
cargo run -p wanna-split-eval -- --model haiku --case experiments/cases/shipping --guidance first.txt --guidance deep.txt --repeat 1 --out runs/shipping-haiku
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
takes 23.4 seconds under the existing wanna-split estimate. The default skips it.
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
   outside the supported search. Compare unaided edits, current wanna-split output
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
   Include functions where wanna-split stays silent. Track missed useful clusters,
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
