# Recommending splits

Run `cargo run -p read-that-back -- path/to/module.py` to get private
helper suggestions. RTB reads the files without editing them. Each
function gets at most one complete plan by default. Use
`--maximum-plans 3` for up to three mutually exclusive alternatives.
`--json` includes the full hierarchy, private locals and interfaces.
The five text styles are described in [self-evaluation](self_evaluation.md).

## How the planner chooses operations

The planner considers adjacent statements in each block of up to 120
statements. This cap bounds the number of ranges per block. It uses the
control-flow checks below without a word threshold. A helper that accounts
for every exit from a branch or the final step can return directly. An
early exit followed by more work needs an explicit caller protocol.
Most operations allow up to three inputs and two outputs. Some complete
loops, branch bodies and builders accept a fourth input. Repeated updates
and an ordered display loop can use five, counting the receiver. Returning
more than two values requires evidence that they describe the same result.
A tracked update crossing the boundary needs an explicit interface.

An ordinary extraction needs a result and usually at least two local names
that the caller can forget. A repeatedly updated accumulator or a parameter
whose uses move together can justify a single hidden name. A two-way
choice can also qualify when each arm assigns the same private local and
the next calculation produces one result for two later statements. The
planner stops counting uses at a write, mutation or deletion. For example,
[the duplicate warning](../../experiments/results/colin-kennedy/index.html?set=rematch#duplicates)
chooses a singular or plural phrase, then builds a summary used in both
the explanation and the return value. The row lookup, code constructor
and text lookup stay in their original order. A call between two
related statements may have effects or raise an exception.

Each producer must contribute to the result through internal dependencies.
The planner
distinguishes assignments to the same name. Rebuilding two unrelated
collections with the same scratch names gives them no common producers.
A literal default can move with its result even if the following branches
always replace it. An independent function call gets no such exemption.
An ordinary pair of outputs needs at least two common internal producers
accounting for at least half the hidden names. One materialized sequence
also suffices when a comprehension and a loop each iterate that same
private sequence to produce the two results. Reusing a variable name
after replacing its contents does not establish that connection.
A sequence of simple named calls generally reads like a workflow already.
One exception is an encoded record with a private aggregate and several
fields derived from the same data.
Special cases include a value followed by a conditional failure guard,
checks that protect a computation, groups of at least three raising checks
and loops that perform work in place. An `assert` alone after a lookup
does not justify a helper. A direct one-input lookup followed by a
missing-value error normally stays visible. A leading lookup can still
pair with a final builder that consumes its result. A computed argument
or a test of the result's contents provides additional evidence.

After a search, the planner checks whether the next raising guard
belongs to that search. It can absorb a failure check on a private flag
or a required result, and can finish a checked collection lookup when
each step feeds the next check or result. The longer range must pass
dataflow and scope checks with the same inputs and one output. Adjacent
failure checks stay together. The
[repository fallback](../../experiments/results/colin-kennedy/index.html?set=rematch#repository)
returns the repository, keeping the intermediate link collection private.

Candidate value rewards hidden names up to ten and boundaries at existing
paragraphs. It charges for inputs, each extra output and ending mid-update.
Weighted interval scheduling compares disjoint plans and drops alternatives
whose corresponding boundaries differ by only one line. Within each
selected operation the same search considers smaller ranges whose hidden
names and outputs stay internal to the parent. Nested interfaces come
from the original source. This is a heuristic. It does not simulate
the edited program or resolve arbitrary aliasing.

### Does the caller still explain something?

A guard followed by an entire implementation and a return rarely needs
a separate helper for the implementation. RTB looks past aliases, simple
argument setup, wrapping a single input in a tuple or list after an
`isinstance` check, and raising guards. A return that forwards the result,
converts it to a container, joins it with a literal separator or repacks
two outputs gives the caller little work of its own. A calculation, a
decision, another field or a meaningful record can justify the extraction.
For a pair of results, fetching a single receiver and immediately packing
the pair also counts as setup. The same rule applies when one result goes
through a single direct call and both go into identically named fields,
or the caller just converts each result with a unary call and returns
the pair. A final operation that consumes two consecutive, identical
destructive reads keeps them together. Leaving the first `pop()` alone
would hide the order in which the stack is consumed.

In [`_numbers`](../../experiments/results/colin-kennedy/index.html#110771)
the loop stays with its entry check. In
[`_build_palette`](../../experiments/results/colin-kennedy/index.html#028444)
the caller would need to finish the palette using a color supplied by the
helper. RTB rejects that cut when only the same method updates and a
forwarding return remain. Direct recursive calls, including calls through
`self` or `cls`, stay visible with the traversal.

A final call that only joins and sends the result can also leave a thin
caller. Moving [the template diagnostics](../../experiments/results/colin-kennedy/index.html?set=second#11f63b/study)
would reduce the function to collecting a message and logging it. The
planner keeps the loop visible. A separate choice about the destination
or an operation that uses another value can justify a split.

### Which scopes can move?

An inner function normally protects its definition and the names it
mentions, including decorators, defaults and annotations. An unrelated
operation elsewhere can still qualify. In
[`_canonicalize`](../../experiments/results/colin-kennedy/index.html#8df51c/caller)
lines 586–601 accept `alias` and `written` and return `problem`. The loop
still reports and removes invalid entries before the second call.

Lines 605–625 own a complete local closure. Their only argument is
`layout`. The helper reads `layout.widgets` once, binds `aliases`, defines
`resolve` and calls it in the same eager comprehensions. Reference
recording and updates to the original object stay in order. The JSON
field `owned_closure` gives the definition's name and captures
(`aliases` and `layout`). A private capture does not become a second
argument. RTB requires a single local resolver whose calls all move
with the binding, a direct field rewrite and a rewrite on each child.
Reassignment, default arguments, decorators, delayed iteration, a
callback used as a value, another local function or a further enclosing
function rule out this pattern.

The planner skips classes inside functions, awaits, nonlocal declarations
and direct references to dynamic scope operations such as `locals`,
`super` and zero-argument `dir()`. A lambda protects its own range
and the names it captures. Unrelated operations can still qualify.
An unshadowed `sorted` can use a key that reads a single attribute of
its own parameter. Separate rules handle a lambda in the caller that
consumes one output of a partition and a print section's item-only sort
key. An explicit `global` declaration and the
references to that binding stay in the caller. In
[`get_environment`](../../experiments/results/colin-kennedy/index.html#ea742b/caller)
the cache lookup and update surround one independent calculation. The
uncorrected version string is the sole input and remains the cache key.

A context manager can suppress exceptions, leaving an assignment
incomplete. The planner traces the possible path past a suppressed error.
A range outside a `with` can qualify independently if all its arguments
are available. A binding that exists only after a successful context
body cannot be assumed to exist afterward. The planner also protects an
earlier local read that could become a global lookup if the assignment
were moved. In
[`_generate_readme_text`](../../experiments/results/colin-kennedy/index.html#382772/caller)
the file read stays in the caller. A later operation uses the parsed
plugins, root and sort order to produce the table section. In
[`write_agentic_html`](../../experiments/results/colin-kennedy/index.html#156886/caller)
the builder computes `tags` and uses it both directly and in the summary.
The row comprehensions, encoding and escaping stay with those fields.
The caller validates the rows and writes the template.

An operation can own a whole context when it also owns its handle and
the effects that depend on it. Examples include reading or writing a
resource per iteration, and reading a file, transforming its contents
and writing back to the same path. The latter requires an unshadowed
`open` for the read, private handles and data, and no caller result.
Each path lookup stays in place. In the
[namespace builder](../../experiments/results/colin-kennedy/index.html?set=rematch#shared)
the final selection takes place only after the marker writes. An
enclosing context could observe partial work and prevents this rule.

A temporary generator expression requires a single synchronous loop
with a simple name or tuple target.
For an unshadowed `min` or `max`, or `join` on a literal string, the
generator must be the only argument, iterate over a name and read only
its own loop bindings in the filters and element.

An unshadowed `next` can take a temporary generator and an optional
literal default. The iterator can be a local name or an unshadowed
`zip` of local names with an optional boolean `strict`. A filter such
as `label.casefold() == wanted` can read a local search key. The
ordinary dataflow checks determine whether that key belongs in the
helper or must be passed in. An iteration variable in an independent
nested generator does not capture the caller's same-named variable.
The iterable is still a real read. For an unknown consumer, RTB only
allows a direct generator argument inside the complete record builder
described above. Its delayed expressions can only read the iteration
bindings. Stored generators and delayed assignments remain excluded.
Static checks cannot account for runtime replacement of builtins.

The planner recognizes arithmetic in `sum`, a comparison in
`any` or `all`, and immediate collection by `tuple` or `sorted`.
Eager `set` and `list` consumers can also use a local or fallback
iterable. A protected generator expression or row mutation can stay in
the caller while a disjoint operation moves. A repeated effectful
operation must not become a short-circuit test. In the
[plugin scan](../../experiments/results/colin-kennedy/index.html?set=rematch#plugins)
`complete_scans` requires both passes to finish before dispatch.
The planner checks known consumer names against module and local
bindings. It keeps a paired slice and both reads in their original
positions. The [contour calculation](../../experiments/results/colin-kennedy/index.html?set=second#0039fc/caller)
returns `area / 2` from a method. The caller assigns `self.area`.
Reading `self._contourStarts` once as a call argument would lose a
second access that the original code performs.

Eager nested lists finish evaluating before the
next stage. RTB can group a list of resolved pairs with the constructor
that consumes both fields, or a nested flattening loop with the
calculation of its extent. The [foreign key example](../../experiments/results/colin-kennedy/index.html?set=second#00b0e1/caller)
has no hidden local. The proposed boundary hides two dependent stages
in one expression. Fusing the stages would change evaluation order.

### Returning a branch result or a final conversion

The JSON flag `returns_branch` tells the editor to return the helper
result directly, keeping all returns and exception handlers inside.
`returns_or_none` also permits falling through to `None`. When a caller
starts with a known `None` default and a handled failure leaves it
untouched, `fallback_none` describes the helper's result on that path.
An ordinary return from the helper resumes the caller in this last case.

In the [version command](../../experiments/results/colin-kennedy/index.html?set=second#0beea9/caller)
the caller decides between showing and changing the version. The change
branch owns the calculation, message and conditional write. The local
replacement of `version` stays inside the operation because no later
statement reads it. The save operation is optional inside that helper.
The dry-run check still precedes the first file access.

The [base-class lookup](../../experiments/results/colin-kennedy/index.html?set=second#05aa54/caller)
can leave the whole function before it produces a value. A search with
bare exits, a lookup, a checked fallback and a final projection can
use `success_flag`. The helper returns `False, None` on either stop
and `True, base_info` on success. The caller tests the flag before
continuing. This preserves even a successful read of `None`. The flag
name avoids parameters, existing reads, bindings and protected names.
The general reading-time model continues to exclude this mixed exit.

An entire branch that streams results can use `yield_from`. The caller
keeps the version tests in [the platform tag generator](../../experiments/results/colin-kennedy/index.html?set=fresh#091177/caller).
Each delegated loop remains lazy. RTB excludes a yield used as an
expression and does not turn a stream into a list.

In [the identifier collector](../../experiments/results/colin-kennedy/index.html#d23de9/caller)
the dispatcher chooses a node type. The selected branch initializes a
collection, contributes items through one of two paths and returns the
collection. Both paths depend on the loop item. Moving the complete
branch preserves the direct lookup and the fallback. The caller still
decides which node types need this work.

The [Vim position conversion](../../experiments/results/colin-kennedy/index.html#3e3af2/caller)
uses the result of a preceding call for both a sentinel check and
offsets on distinct indices. One path returns an empty sequence. The
other returns a sequence of records containing the offsets and constants.
The JSON field `converts` names the single input. The caller returns
the helper's result directly. A bare guard and a simple projection
do not supply this evidence.

### Reusing a helper at multiple sites

In [the block parser](../../experiments/results/colin-kennedy/index.html#9f5a91/caller)
two branches select different inputs for one computation. RTB compares
branch endings that build an empty list, transform and filter each item,
append it conditionally, then return the list or convert it to a tuple.
It maps the input, accumulator and item to distinct roles before
comparing syntax. Literals, attributes, tests, call order and return
conversion must match. The two uses of `blocks` in this example have
different roles.

Each site passes its own dataflow checks. A plan groups all matching
sites with the same `reuse` value, the first site's starting line. The
`returns` field records each original return expression. The calls stay
in their respective branches. This comparison is limited to a single
function and at most sixteen candidate endings. Reading time supplies
no evidence of equivalence.

Repeated updates use the same `reuse` identifier without a return.
In [minimum branching](../../experiments/results/colin-kennedy/index.html?set=second#049a09/caller)
the first operation calculates the transformation parameters. A shared
helper then restores weights and clears the cache for each graph.
The record being written must appear in the loop target and the right
side must read the same field. After normalizing the owner and item
names, the whole loop and its following call must match. Each site
passes its own dataflow checks. The owner is the first argument and
is listed in `mutates`. Every call stays at its original position,
including when another computation runs between matching updates.

When two loops fill and then convert their own accumulators, `reuse`
can accompany both `mutates` and `outputs`. In the
[requirement expansions](../../experiments/results/colin-kennedy/index.html?set=rematch#moverequirements)
each initializer runs in the caller before the corresponding source
attribute is read. The second argument in `inputs` can therefore be a
single attribute expression. Each call completes the conversion before
the next initializer runs. Both loops must match after normalizing the
source and accumulator roles.

### Repeated sections

The planner groups repeated report sections. Each `print_section`
owns an empty message, heading and formatted row loop. Templates, sort
keys and option reads stay under their original branch. The
[report caller](../../experiments/results/colin-kennedy/index.html?set=rematch#report)
retains the literal separators. The planner also recognizes repeated
configuration calls on sibling receivers, keeping each receiver's action
registration with its settings.

### Building a result after a checked lookup

In [`Directive.run`](../../experiments/results/colin-kennedy/index.html#fe2413/caller)
the caller chooses a target, retrieves the source and handles lookup
failures. Lines 303–332 turn a successful result into code nodes. An
illustrative caller ends with this step.

```python
return self._build_code_nodes(
    result, include_documentation=is_link_requested, include_source=is_source_requested
)
```

The range ends with a direct return of a private name. A call in the
caller produces an input that the next guard checks before returning
or raising on failure. The lookup can be the final statement of a
`try` without `else` or `finally`. A check on a parameter alone would
leave a thin wrapper.

The helper can start by conditionally replacing the checked input.
It builds at least two private locals in sequence, each derived from
the previous value. At least two conditional updates work on the final
object. A field write or method call on that object qualifies. A call
that takes the object as a direct argument must also use the checked
input. Such calls can populate the result, though the analysis cannot
prove what an arbitrary call does. Supporting calls such as logging
keep their positions. In JSON, `returns` names the final local and
`outputs` is empty. The caller never binds `node` or `results`.

### Selecting between complete strategies

In [`_simple_candidate`](../../experiments/results/colin-kennedy/index.html#d56976/caller)
the choice of strategy stays in the caller along with the initial
dictionary. Lines 204–210, 212–217 and 218–225 each obtain a value,
explain a rejection or fill the record, then return the branch's result.
The last range implements the default. The three helpers form one plan.
Selecting only one would leave the caller at two levels of detail.

The caller creates a local dictionary and tests the same parameter
against at least two distinct literals. Consecutive `if` statements and
an `elif` chain can both make this choice. All branches, including the
default, must qualify. Each reads a second parameter to obtain a local
value. Independent branches can use the same spelling for their local
if no other code needs the binding. At least one guard checks the value
and returns a rejection pair. The success path writes the value to a
distinct literal key and returns the dictionary with the same literal
status in every branch.
Each branch needs an additional check or field. All share a two-input
interface, and the dictionary can only occur in field stores and the
success return. JSON identifies it as `fills`. The caller directly
returns each helper's answer, including failures.

The shorter dispatcher makes the choices easy to scan. Comparing rejection
rules across branches now takes more navigation. The [rewrite comparison](../../experiments/results/colin-kennedy/index.html#d56976/rewrites)
illustrates this trade-off.

### Resolving one provisional value

In [`add_action`](../../experiments/results/colin-kennedy/index.html#692aea/caller),
lines 347–368 become `hierarchy = _resolve_hierarchy(action, context)`.
The caller still needs the cache key. The helper owns the fallback
rules, validation and conversion, even though there are no hidden names.

One local starts with an input identified by `resolved_from`. The
operation stays within its own block, even inside a branch. Each
intervening assignment to it can leave the old value in place. A
conditional tests the input or provisional value. A `try` can keep the
previous value on an exception. The final guard must test that local
and raise on failure. The conversion must consume and replace the same
local. The complete operation earns the same five points as checks that
protect a calculation. A separate write or independent action in an
exception handler breaks the group.

The order matters. When `context` is false, the code tries
`action.get_hierarchy()`. It still tries `context.get_hierarchy()`
after success. Converting the second attempt into an `else` can change
the result, side effects and exceptions.

### Three results from one traversal

In [`menu_path`](../../experiments/results/colin-kennedy/index.html#ce577d/caller)
the loop on lines 1643–1670 looks up one item for each path segment.
The item supplies a label for the path and becomes the last match. It
can also change the position used for the next lookup. The caller can
forget eight local names and still decide whether to list, check or
trigger the selected item.

```python
current, found, walked = _walk_menu_path(menus, ref, registry, segments)
```

This exception requires three adjacent initializers, including a fresh
empty list, followed by a top-level `for` loop. At least three local
names disappear. A later `if` must use a result. A helper that only
forwards three values through its caller earns no recommendation.

The planner traces the assignments on up to 16 paths through a single
iteration. It excludes paths ending in a raise. Every continuing path
must derive the item from a loop binding, save it and append a value
derived from it. At least one lookup must depend on the incoming
position and at least one path must update that position from the item.
A branch that tests the item before assigning an unrelated value fails
this check. A no-argument method on the next position can run immediately
before entering it. The three defaults stay with the loop so the helper
can return the original values on empty input.

### Multiple bindings from one decision

[Node-set validation](../../experiments/results/colin-kennedy/index.html?set=second#018693/caller)
normalizes several arguments under the same policy and checks them
together. The new bindings cross the boundary only after all checks
succeed. The planner also recognizes a pair of complementary products
such as a set of extracted fields and the rest of a mapping. The latter
operation can modify the mapping in place, so `mutates` names it even
when the helper also returns values.

The five [normalized reduction fields](../../experiments/results/colin-kennedy/index.html?set=fresh#18c310/caller)
come from one result. The operation includes dispatch, padding, defaults
and iterator consumption. The fields keep their original unpacking order.
Independent outputs from several successive tasks lack this evidence.

### Parameters the caller only passes through

In [`expand_paths`](../../experiments/holdout/rez/expand-paths/source.py#L20-L36),
lines 21–33 check `fallback` twice and use it to resolve a relative path.
An editor can leave the following decision in the caller.

```python
if not os.path.isabs(path):
    path = _resolve_relative_path(path, fallback)
```

The caller still mentions both parameters. It can forget the requirements
on `fallback` and the details of joining and normalizing. The existence
check applies to absolute and relative paths and stays outside the helper.

- A parameter earns credit if all its body mentions fit inside the range
  and at least two separate statements use it. A reference solely in a
  `raise` still counts toward the interface but earns no credit. A store,
  deletion, tracked mutation or shadowing by a comprehension disqualifies
  that parameter. Each qualifying parameter earns two points, up to four
  total, and still incurs the ordinary input cost. A hidden local earns
  four points.
- To support a single hidden local, one such parameter must occur in at
  least three statements and the range must end without a tracked mutation.
  All producers must still contribute to the output.
- With no hidden locals, at least two adjacent checks can precede a
  calculation. Each check consists of an `if` with a single `raise` and no
  other branch. Every predicate and the first calculation use the same
  qualifying parameter directly. Merely reading fields or keys of the
  same container does not establish that connection. The calculation uses
  plain single-name assignments leading to one result. The guards earn
  five points, like a calculation followed by a failure check.

The JSON fields `forwarded` and `guarded_input` identify these parameters
when present. The `hidden` list contains only names the caller can drop.
The [comparison](../../experiments/results/forwarding.md) tests where a
parameter helps and where the operation is too small.

### Replacing a local value

The same name can appear in `inputs` and `outputs` when a single final
assignment replaces the incoming value. The helper takes the old value
and returns the replacement on success. The call stays in the same block.
An exception while computing the new value leaves the caller's original
binding intact. Earlier assignments to inputs, augmented assignment,
tracked mutation, deletion and direct method calls on the replaced
variable rule out this case. An unbound local read needs its binding
inside the helper or the name could resolve to a global.

In [version editing](../../experiments/results/colin-kennedy/index.html?set=rematch#bumpversion)
`edits_replacement` marks a top-level call that replaces a local followed
by conditional edits to the result. Its caller assigns back on success.
The result may share state with the argument. Changing the call, copying
the object or moving a write could change what other references observe.

RTB reasons about whole statements. It keeps nested calls such as
`normpath(join(...))` intact. It cannot establish the purity of arbitrary
calls. The [path checks](../../experiments/test_path_resolution.py) verify
the order and number of calls, including failures during joining and
normalization, in reviewed rewrites.

### Repeated length checks

In [`GoogleStyle.draw`](../../experiments/results/colin-kennedy/index.html#8728ed/caller)
the spacing calculation on lines 156–169 starts with an empty list,
stores an unused length, then checks the length again during iteration.
RTB keeps both calls in place. A length check can have effects or raise,
and the two calls can produce different values.

This exception requires an empty list or dictionary, an unused assignment
of `len(collection)` and a loop over the same collection, directly or
through `enumerate`. The repeated length must affect loop control or the
result. The collection has no other uses in the range and all standalone
calls in the loop act on the fresh result. The unused name appears in
`hidden` but earns no score or credit for repeated use of a parameter.
JSON names the expression in `repeated_call`. Each text style specifies
that the unused assignment runs exactly once before the loop, even on
empty input. The second evaluation keeps its position inside the loop.
The original iteration and append operations stay intact.

### Choosing a value and applying it

In [the assignment widget](../../experiments/results/colin-kennedy/index.html#349b1f/caller)
one helper selects a value from two modes of the same object. Its
literal default survives when neither test matches or a lookup fails
under the original handler. This decision can earn a helper even when
there are no private locals. A separate helper looks up a collection,
skips selected items and sends the computed values to a component of
the same owner. The reference object remains available to the caller.

### Related writes

The planner recognizes several ways an operation can finish without a
return value. Each requires evidence of one job and work left in the caller.

- [Publishing settings](../../experiments/results/colin-kennedy/index.html#a0b392/caller)
  follows a change to a record. The ending acquires a receiver, reads
  its state, temporarily changes it, writes the record and restores
  that state with the same method. Related setup can travel with the
  acquisition. Restoration remains on the original success path.
- [Setting version fields](../../experiments/results/colin-kennedy/index.html#bbdfa5/caller)
  unpacks a result and writes several fields on the same receiver.
  The assignments consume all the parts and combine some of them.
  An unrelated write ends the group.
- [Configuring dynamic modules](../../experiments/results/colin-kennedy/index.html#0acac3/caller)
  starts with a single assignment to an external attribute. A filtered
  list comprehension projects an item field and tests the same item
  with both a method call and a keyed lookup. The operation takes no
  local inputs. The loop variable is already private to the comprehension.

- [Project metadata](../../experiments/results/colin-kennedy/index.html?set=second#18ac49/caller)
  and packaging configuration update separate sections of the same
  document. The outer calls modify `content`. Inside the first helper,
  `caller_append` keeps the list lookup and append after the validated
  record has been built. This preserves failure order.
- [Pipeline annotations](../../experiments/results/colin-kennedy/index.html?set=second#0668a1/caller)
  affect a selected local callable. Both definitions and the selector
  stay in the caller. The helper updates the matching set of fields,
  leaving the choice of callable and its captures intact.
- [Streaming a file](../../experiments/results/colin-kennedy/index.html?set=second#0ac3c0/caller)
  has one inner resource, a repeated read and two ordered consumers of
  the same chunk. The caller owns the outer resource. Both consumers
  must be bound before entering the operation, including when an earlier
  context suppresses an error. The helper updates both original objects.

### Loops that perform work in place

An ordinary `for` loop with no output needs a call whose return value is unused
in its body. The operation can include one preceding statement that
prepares a value for the loop. At least two local names must disappear.
Tracked mutations, explicit deletions and reassignments to inputs rule
it out. A handler's implicit cleanup is local when its exception name
is hidden, bound once, read only in the handler and then expired.
A parameter, a captured name or a second binding fails this check.

For four inputs, the loop body must contain exactly one standalone call.
One input must be the function called directly, used only as the callee
in this range. The call must receive a local from inside the loop, either
directly or as part of an argument expression. All four inputs still
appear in the interface and contribute to its cost.

An [ordered display loop](../../experiments/results/colin-kennedy/index.html?set=second#0d0e46/caller)
can take four arguments plus its receiver. The same collection feeds
the filtered and sorted alternatives. The final loop consumes that
selection and sends the result to two methods on the same receiver.
The preceding heading remains visible in the caller.

The [line justification helper](../../experiments/results/colin-kennedy/index.html?set=fresh#056702/caller)
returns one finished line. The `assignment` field records the target
that stays in the caller and the value the helper returns. The guard
and the indexed store remain in the loop so completed lines still
change before a possible later failure.

In [the alert example](../../experiments/cases/alerts/source.py), lines
23–26 read `config["limit"]`, slice the lines and call `send`. The
operation needs `config`, `endpoint`, `lines` and `send`. Only the
helper needs `limit`, `start` and `chunk`. The empty-result guard stays
before the call, so a batch with no alerts never reads the limit. The
caller still reports the number of lines after the last successful send.

### Sections that append to a local list

In [`describe_layout`](../../experiments/results/colin-kennedy/index.html#a81240/caller)
the caller chooses the window, creates the report and returns both text
and structured data. Rows, columns, tab order and label pairs each
produce a section. Lines 822–841 append the tab order to `lines` **and**
return `tab_refs`. The list remains the same object throughout. The call
stays in place so registration and formatting keep their original order.

RTB permits one list built from local list literals. A heading and a loop
append to it, another append exists outside the range without an intervening
reassignment, and at least two
local names disappear. A section can include connected setup before an
`if` that writes the heading and loops over details. The planner prefers
that unit to extracting only the loop inside the condition. It avoids
returning a partially built list when later sections still write to it.

Every mention of the list in the section must be the receiver of a
standalone one-argument `append`. Another tracked input update, deletion,
or independent standalone call rules it out. The section may build local
collections and return at most one related value. It can return the
collection that the detail loop iterates or a value derived from the
same local collection in the conditional section. JSON identifies the
existing list in both `inputs` and `appends_to`. Only a separate returned
value appears in `outputs`. Every text style spells out the in-place effect.

In [plugin downloads](../../experiments/results/colin-kennedy/index.html#0a2b0a/caller)
one pass separates rejected rows from accepted results. The caller
creates the rejection list and chooses the root directory. The helper
appends rejected rows to that list and returns the new collection.
Filtering and deduplication stay in order. The caller converts the
accepted results into rows. Two independent accumulators without this
connection do not qualify.

Some operations only make sense as a pair. Two ordered passes can
append to the same caller-owned list, fill aligned rows, or defer
updates for a second pass. Each operation must have a usable interface
and retain the bindings that actually connect the two passes.
In [pair positioning](../../experiments/results/colin-kennedy/index.html?set=second#0074cd/caller)
the initialization loop appends to an already attached list. The caller
updates the count before the second helper fills a separate table.
Combining the ranges would bury that ordering.

### Where the calls belong

The `deep` display lists the original caller's calls first. Each optional
group of inner calls appears under the private helper that owns them.
When a local passes between those calls and stays private to the group,
the display identifies it there. An editor who skips an outer extraction
also skips its inner suggestions.

For [the documentation lookup](../../experiments/cases/links/source.py)
lines 5–21 take a package and produce links. The caller can check the
configuration, collect links and merge them. Inside collection, lines
5–12 resolve packages and lines 13–20 look up documentation. The set of
packages connects these two steps. The merge only needs the links.
This distinction lets an editor consider more detail inside collection
without requiring the original caller to manage dependency resolution.

## Reading-time comparison model

The `score_source` library function retains a separate scoring model for
comparing recommendations on long functions. The confidence, codes and
word-based ranking below describe that model. Its control-flow checks
also supply candidate interfaces to the planner.

### Confidence

Confidence says how cleanly the variables separate. It does not say how useful
the split is and it is not a probability.

- Clean (0.75 and up): few values go in, at most a few come out, and several
  variables move away. This is a good opportunity for a new function.
- Shares variables (0.5 and up): possible, but check each value.
- Tangled: many values cross, or a shared value changes along the way. Moving
  the code could change behavior.

A run of statements loses confidence for every input past three, every output
past one, every group of statements that shares no variables with the rest, and
every input that it changes for later code to use. It gains confidence for each
variable that moves away with it, because the original function no longer
mentions that name. The first three add to the confidence. Any others only make
up for values that cross, and never for unrelated groups of statements.
Otherwise the longest mixture would win. An input never counts as moved away. Statements that only check something and
then return or raise count as one group, because they do one thing together.

A variable that has no value on some paths is never part of a clean split. The
report lists it, because passing or returning it can fail where the original did
not.

## Following every path

The program follows each path through the function, one small step at a time. A
value comes out of a run only if a path that wrote it reaches code that reads
it. An old value goes in only if a path can carry on without replacing it. This
is where `raise` and `return` help. After the example below, `count` has always
been written, because the other path never gets there.

```python
try:
    count = read(path)
except KeyError:
    raise LookupError(path)
```

- An error can happen at almost any step of a `try`, so its handler may see any
  value that the body wrote so far. A new function gives nothing back when it
  raises. If a handler or a `finally` outside of the run reads a value from the
  run, the run cannot move.
- A `finally` is followed once for each way to get there, because it then goes
  on in that direction.
- `with` is assumed to let errors through. The exceptions are a name with
  `suppress` or `raises` in it, and a body that never gets to its end while more
  code follows it.
- `while True` only ends with `break`. A `match` can match nothing unless its
  last case takes everything.

## Early returns

| Paths through the run | What the caller does | Code |
|---|---|---|
| All return, raise or reach the end of the function | Returns the result | RTB205 |
| Some return, and never `None` | Returns the result if it is not `None` | RTB206 |
| Some return, possibly `None` | Needs to be told whether to stop | RTB207 |

A result is never `None` if the code just checked it, such as
`if url: return url`, or if it is written that way, such as `return False`. The
check has to be on a local variable. `if self.url: return self.url` does not
count, because an attribute can give a different value each time.

RTB207 loses a lot of confidence, because the signal is an extra result that is
easy to get wrong. A run that returns early never moves if later code also needs
a variable from it.

`raise` needs nothing from the caller, not even a bare one in a handler.

## What can move

Neighboring statements in the same block can move together. A `break` or
`continue` can only move with its loop. A run with `yield`, `global` or
`nonlocal` never moves, and neither does one that writes a variable declared
that way.

A nested function sees every later change to the variables that it uses. A run
cannot move if it would leave the nested function and a new value on different
sides. A lambda given to `sorted`, `min`, `max` or `.sort` is done when the call
is, and so is a generator given straight to a call. Neither has this limit.

When it is unclear if a variable is still needed, it is reported as needed.

A method call whose result is ignored, such as `names.add(name)`, is assumed to
change its variable. These are not noticed:

- Two variables that refer to the same object.
- A generator which outlives the call that it was given to.
- Any other `with` that hides errors.
- A call that never returns, such as `sys.exit()`. The code after it is assumed
  to run, which can only lower the confidence.

## Codes

Every kind of finding has a code. RTB1xx is about reading time and RTB2xx is
about splits. The code always comes right after `file:line:`, and JSON has it in
`code`.

| Code | Finding | What the reader does |
|---|---|---|
| RTB101 | Over the soft limit | Considers splitting |
| RTB102 | Over the hard limit | Splits |
| RTB201 | Clean | Moves the lines |
| RTB202 | Shares variables | Checks each value first |
| RTB203 | Tangled | Leaves it or untangles it first |
| RTB204 | Checks that only raise | Moves them, and calls them as a statement |
| RTB205 | Finishes the function | Moves the lines and returns the result |
| RTB206 | Returns early, never `None` | Tests the result for `None` |
| RTB207 | Returns early, possibly `None` | Leaves it or adds a signal |

RTB204 to RTB207 come before RTB201 to RTB203, because skipping what they ask
for breaks the code. The confidence is still next to them.

A code never changes its meaning once it is assigned. A finding that goes away
retires its code. A new kind of finding gets the next free number.

The report library explains only the codes and labels that were reported. It describes
the findings of this program and never the code that was checked.

## Choosing between splits in the reading-time model

A run never holds more than three quarters of the words of its function. Moving
the whole body always looks clean, because there is nothing left to share
variables with, but it only leaves a wrapper behind. Above 65% a split counts
for half.

The recommendations are the set of runs that is worth the most in total without
any overlaps. Worth grows more slowly than length, so two clean ideas beat one
long mixture. Every split has a fixed cost, because each new function is another
name to learn. Without that cost, every two-line guard becomes a recommendation.
An early return also costs the words that the caller needs to check for it.

The program never suggests a name. It only knows how values move, not what they
mean.
