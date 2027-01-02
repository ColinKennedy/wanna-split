# Recommending splits

Run `cargo run -p wanna-split -- path/to/module.py` to get private
helper suggestions. wanna-split reads the files without editing them. Each
function gets at most one complete plan by default. Use
`--maximum-plans 3` for up to three mutually exclusive alternatives.
`--json` includes the full hierarchy, private locals and interfaces.
The five text styles are described in [self-evaluation](self_evaluation.md).
Use [`--show-source`](cli.md#preview-the-source) with any text style to
inspect the original Python for each surviving operation.

## How the planner chooses operations

The planner considers every run of neighboring statements in each block of
up to 120 statements. Two parts of it look for helpers.

- The **recognizers** each know one kind of operation, such as a section of
  a report. They are the modules in
  [`planner/`](../../wanna-split/src/splits/planner/).
- **[Evidence](../../wanna-split/src/splits/planner/evidence.rs)** needs no name for
  an operation. It adds up facts about each range that can move.

They decide in this order.

1. **Recognized operations win.** A recognizer can be sure of a range, find
   ranges that belong together or find several places for one shared helper.
   Evidence then has no say in that function.
2. **Evidence comes next.** In every other function of at least 17
   statements, the ranges compete on [facts](#the-best-choice).
3. **Plausible shapes fill the gaps.** Some ranges only look like one
   operation to a recognizer. wanna-split uses them where nothing stronger overlaps.

The order matters. With plausible shapes before evidence, wanna-split loses 16 of
the
[clear boundaries](self_evaluation.md#2-does-wanna-split-find-the-boundaries-of-readable-functions).

### When evidence needs support

A function with fewer than 17 statements, including nested ones, is easy to
follow as it is. Evidence has no say there and the recognizers decide alone.

A range with more than 85% of the function's lines is nearly the function
itself. Evidence can only suggest it if it overlaps a range that a recognizer
finds plausible.

### Ranges that can move

For evidence, [`safety.rs`](../../wanna-split/src/splits/safety.rs) and the
[path analysis](#following-every-path) decide this alone. How useful a range
looks never matters here. The recognizers share the path analysis and add
[their own rules](#which-scopes-can-move). A range stays if any of these
hold.

- It needs more than four inputs, gives back more than two values or shares
  a line with other code.
- It returns on some paths and carries on after others.
- A nested function, an error handler or a `with` could see a different value
  of a variable than before. A plain `open` is no such `with`.
- It needs a value that only an earlier `with` sets. The `with` could hide an
  error, and the value would be missing.
- It contains `yield`, `await`, `global` or `nonlocal`.
- It depends on the function that runs it, as `super()`, `sys._getframe()`
  and `warn(..., stacklevel=2)` do. The recognizers check for calls that
  count their callers too.

Functions with a `with`, a nested function, a lambda or a generator get
suggestions like any other. Only the ranges that such code ties down stay. A
function that can look up all its variables by name, as `locals()` and
`eval()` do, gets none.

A range that always ends the function with a value can move too. The caller
then returns the helper's result, and JSON has `"returns_branch"`. Inputs
that a helper may change in place are not results. JSON lists them in
`mutates` if a recognizer has checked the changes and in `changed` if not.

### Ranges that the caller needs

Some ranges could move, but the caller would be harder to follow without
them. Evidence never suggests these.

- A recursive call, or a range that gives back a nested function. There is one
  exception, for [a branch that builds it](#local-functions-that-move-with-their-use).
- Fewer than six lines inside or around a `with`. They lose the reason for it.
- The one branch that does all the work of a function.
- A range that starts with a value that nothing reads. A plain default may
  come along with the branches that replace it.
- A range that leaves behind the default of its own result. `name = None`
  says little without those branches.
- A `raise` that a handler right around the range catches. It is a jump to
  that handler.
- A result that a `lambda` reads.
- A test that calls a function for each item, such as
  `any(is_valid(item) for item in items)`.
- A test like `any(isinstance(item, Kind) for item in items)`. It can pick
  between two local functions, so it only moves together with them.

### Complete operations

Evidence only speaks for a range that is one whole step.

- It has more than one statement, or a single loop, branch, `try` or `with`.
- It has at most three inputs and two results.
- It hides at least two names that the caller no longer sees. One is enough
  if the range has five lines or more and is not a lone `try` that fills a
  branch. A name counts as hidden if its value never leaves the range, even
  if other code reuses the name.
- It gives something back, ends the function or ends with an effect. Plain
  statements with nothing but effects, such as setting fields, are no step.
- The line before it does not merely prepare one of its inputs, and the line
  after it does not merely rename its result.
- It is more than a sequence of assignments of calls. Those already read as
  a list of steps, like the body of
  [`levels`](../../experiments/cases/levels/reference.py).
- It does not join two complete operations that need nothing from each other.

### The best choice

No single fact settles whether a range is one operation.
[`facts.rs`](../../wanna-split/src/splits/planner/evidence/facts.rs) collects 49 of
them, such as the number of inputs, whether only the next step needs the
result, and the share of the function that would move. A few combine two
others, because a fact can mean more beside another one. A range that fills
a whole branch says little by itself, but it is a natural helper if it also
ends the function. Each fact has a weight, and the sum says how strongly the
evidence speaks for the range. wanna-split suggests nothing below zero.

Two long steps can hand over a single value, as in
[`github-pull-request`](../../experiments/cases/github-pull-request/source.py).
Lines 18–28 find the maintainers and lines 29–41 find the reviewers. One
helper could hold both, but that counts against it.

Ending the function also counts against a range, because the caller would
lose its result. A last step of 6 lines or more gets most of that back if it
directly follows another helper in the plan and needs nothing but the result
of that helper. In
[`dependencies`](../../experiments/cases/dependencies/source.py), lines 8–24
collect the namespaces and lines 25–42 find their files, so the caller only
names its steps.

The [weights](../../wanna-split/src/splits/planner/evidence/weights.rs) come from
[`fit_evidence.py`](../../experiments/fit_evidence.py). It learns them from
about 2,000 functions whose authors had already written the helpers. Run it
again after changing a fact. Never edit `weights.rs` by hand. The
[self-evaluation](self_evaluation.md#real-functions-that-informed-nothing)
explains where the functions come from.

A few shapes read as one operation because of how they are written. They are
a value followed by its failure guard, checks that protect a computation,
groups of at least three raising checks, loops that perform work in place
and values that several steps build together. A shape adds a little to the
evidence. In a function without a `with`, a nested function, a lambda or a
generator, a shape is always worth something, even if the evidence says
less.

[Copies](../../wanna-split/src/splits/planner/evidence/repeats.rs) of nine lines or
more add to the evidence with every line. They call the same functions and
methods in the same order. Their local names, their constants and the
attributes that they read from a local can differ, as in
[`import-mover`](../../experiments/cases/import-mover/source.py), where
lines 12–22 and 23–33 expand two arguments. All copies get the same value,
so a plan never cuts them differently.

Weighted interval scheduling, a search for the best set of ranges without
overlaps, picks the ranges of a plan. It drops alternatives whose
corresponding boundaries differ by only one line. Within each selected
operation the same search considers smaller ranges whose hidden names and
outputs stay internal to the parent. Nested interfaces come from the
original source. The planner does not notice two names for one object, or an
object that cleans up when its last name disappears, such as
`TemporaryDirectory`.

### What the recognizers accept

Most recognizers allow up to three inputs and two results. Some complete
loops, branch bodies and builders accept a fourth input. Repeated updates
and an ordered display loop can use five, counting the receiver, the object
that a method belongs to. More than two results have to describe the same
thing. The interface has to spell out a change to an input, and an early
exit that more work follows.

A plausible range usually gives a result and hides at least two local names.
One name is enough if several statements update an accumulator, a variable
that collects a result, or if the uses of a parameter move together. A
two-way choice also qualifies when each arm assigns the same private local
and the next calculation produces one result for two later statements. The
count of uses stops at a write, mutation or deletion. For example,
[the duplicate warning](../../experiments/results/colin-kennedy/index.html?set=rematch#duplicates)
chooses a singular or plural phrase, then builds a summary used in both the
explanation and the return value. The row lookup, code constructor and text
lookup stay in their original order, because a call between two related
statements may have effects or raise an exception.

Each statement that makes a value must contribute to the result. Assignments
to the same name count separately, so two unrelated collections that reuse
the same scratch names stay unrelated. A literal default can move with its
result even if the following branches always replace it. An independent
function call gets no such exemption. Two results need at least two common
internal values that account for at least half the hidden names. One
finished sequence also suffices when a comprehension and a loop each iterate
over it to produce the two results. A sequence of simple named calls already
reads like a workflow. One exception is an encoded record with a private
aggregate and several fields derived from the same data.

The [shapes](#the-best-choice) that add to the evidence are plausible ranges
too. An `assert` alone after a lookup does not justify a helper. The
recognizers leave a direct one-input lookup and its missing-value error in
the caller. Such a lookup can still pair with a final builder that consumes
its result. A computed argument or a test of the result's contents is a
reason to move it.

After a search, a recognizer checks whether the next raising guard belongs
to that search. It can absorb a failure check on a private flag or a
required result, and can finish a checked collection lookup when each step
feeds the next check or result. The longer range must pass the dataflow and
scope checks with the same inputs and one output. Adjacent failure checks
stay together. The
[repository fallback](../../experiments/results/colin-kennedy/index.html?set=rematch#repository)
returns the repository, keeping the intermediate link collection private.

Points rank the plausible ranges. A range gains them for hidden names, up to
ten, and for edges at existing paragraphs. It pays for inputs, each extra
output and ending in the middle of an update. The next section covers every
suggestion. Most of those after it describe single recognizers.

### Does the caller still explain something?

A guard followed by an entire implementation and a return rarely needs
a separate helper for the implementation. wanna-split looks past aliases, simple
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
helper. wanna-split rejects that cut when only the same method updates and a
forwarding return remain. Direct recursive calls, including calls through
`self` or `cls`, stay visible with the traversal.

A final call that only joins and sends the result can also leave a thin
caller. Moving [the template diagnostics](../../experiments/results/colin-kennedy/index.html?set=second#11f63b/study)
would reduce the function to collecting a message and logging it. The
planner keeps the loop visible. A separate choice about the destination
or an operation that uses another value can justify a split.

### Which scopes can move?

This section covers the recognizers. Evidence follows only the rules for
[ranges that can move](#ranges-that-can-move) and
[ranges that the caller needs](#ranges-that-the-caller-needs). It can still
suggest a range that a recognizer holds back here.

For a recognizer, an inner function normally protects its definition and the
names it mentions, including decorators, defaults and annotations. An
unrelated operation elsewhere can still qualify. In
[`_canonicalize`](../../experiments/results/colin-kennedy/index.html#8df51c/caller)
lines 586–601 accept `alias` and `written` and return `problem`. The loop
still reports and removes invalid entries before the second call.

Lines 605–625 own a complete local closure. Their only argument is
`layout`. The helper reads `layout.widgets` once, binds `aliases`, defines
`resolve` and calls it in the same eager comprehensions. Reference
recording and updates to the original object stay in order. The JSON
field `owned_closure` gives the definition's name and captures
(`aliases` and `layout`). A private capture does not become a second
argument. wanna-split requires a single local resolver whose calls all move
with the binding, a direct field rewrite and a rewrite on each child.
Reassignment, default arguments, decorators, delayed iteration, a
callback used as a value, another local function or a further enclosing
function rule out this pattern.

The recognizers skip a whole function if it has a class inside, an `await`,
a `nonlocal` declaration or a direct reference to a dynamic scope operation
such as `locals`, `super` or zero-argument `dir()`. A short function like
that gets no suggestion, because evidence has no say there. A lambda
protects its own range and the names it captures. Unrelated operations can
still qualify. An unshadowed `sorted` can use a key that reads a single
attribute of its own parameter. Separate rules handle a lambda in the caller
that consumes one output of a partition and a print section's item-only sort
key. An explicit `global` declaration and the references to that binding
stay in the caller. In
[`get_environment`](../../experiments/results/colin-kennedy/index.html#ea742b/caller)
the caller keeps the cache lookup and update. Lines 419–435 find the
environment for a given version. The uncorrected version string is the sole
input and remains the cache key.

A context manager can suppress exceptions, leaving an assignment incomplete.
The recognizers trace the possible path past a suppressed error. A range
outside a `with` can qualify independently if all its arguments are
available. A binding that exists only after a successful context body cannot
be assumed to exist afterward. The recognizers also protect an earlier local
read that could become a global lookup if the assignment were moved. In
[`_generate_readme_text`](../../experiments/results/colin-kennedy/index.html#382772/caller)
the file read stays in the caller. A later operation uses the parsed
plugins, root and sort order to produce the table section. In
[`write_agentic_html`](../../experiments/results/colin-kennedy/index.html#156886/caller)
the builder computes `tags` and uses it both directly and in the summary.
The row comprehensions, encoding and escaping stay with those fields. The
caller validates the rows and writes the template.

A recognized operation can own a whole context when it also owns its handle
and the effects that depend on it. Examples include reading or writing a
resource per iteration, and reading a file, transforming its contents and
writing back to the same path. The latter requires an unshadowed `open` for
the read, private handles and data, and no caller result. Each path lookup
stays in place. In the
[namespace builder](../../experiments/results/colin-kennedy/index.html?set=rematch#shared)
the final selection takes place only after the marker writes. An enclosing
context could observe partial work and prevents this rule.

A temporary generator expression requires a single synchronous loop
with a simple name or tuple target.
For an unshadowed `min` or `max`, or `join` on a literal string, the
generator must be the only argument, iterate over a name and read only
its own loop bindings in the filters and element.

An unshadowed `next` can take a temporary generator and an optional literal
default. The iterator can be a local name or an unshadowed `zip` of local
names with an optional boolean `strict`. A filter such as
`label.casefold() == wanted` can read a local search key. The ordinary
dataflow checks determine whether that key belongs in the helper or must be
passed in. An iteration variable in an independent nested generator does not
capture the caller's same-named variable. The iterable is still a real read.
For an unknown consumer, they only allow a direct generator argument inside
the complete record builder described above. Its delayed expressions can
only read the iteration bindings. Any other stored generator stops the
recognizers. Static checks cannot account for runtime replacement of
builtins.

The recognizers also know arithmetic in `sum`, a comparison in `any` or
`all`, and immediate collection by `tuple` or `sorted`. Eager `set` and
`list` consumers can also use a local or fallback iterable. A protected
generator expression or row mutation can stay in the caller while a disjoint
operation moves. A repeated effectful operation must not become a
short-circuit test. In the
[plugin scan](../../experiments/results/colin-kennedy/index.html?set=rematch#plugins)
`complete_scans` requires both passes to finish before dispatch. The
recognizers check known consumer names against module and local bindings.
They keep a paired slice and both reads in their original positions. The
[contour calculation](../../experiments/results/colin-kennedy/index.html?set=second#0039fc/caller)
returns `area / 2` from a method. The caller assigns `self.area`. Reading
`self._contourStarts` once as a call argument would lose a second access
that the original code performs.

Eager nested lists finish evaluating before the
next stage. wanna-split can group a list of resolved pairs with the constructor
that consumes both fields, or a nested flattening loop with the
calculation of its extent. The [foreign key example](../../experiments/results/colin-kennedy/index.html?set=second#00b0e1/caller)
has no hidden local. The proposed boundary hides two dependent stages
in one expression. Fusing the stages would change evaluation order.

### Local functions that move with their use

A local function is hard to move alone, because it uses the variables around
it. The [rule](../../wanna-split/src/splits/planner/local_functions.rs) moves it
together with the code that needs it. There are two forms:

- **A loop calls it.** The assignments and functions before the loop come along,
  and later code needs none of the functions. The helper takes the inputs and
  returns at most one value.
- **A branch builds it.** Every path of an `if` with an `else` ends by defining
  the same function, and only that function comes out. The caller must not need
  the same decision again.

The range has to hold at least eight lines, every local function and at most
three quarters of the function. A function that only builds and returns another
one is already that helper. As everywhere, nothing that the local functions use
may get a new value after the range. A call that counts its callers, such as
`warn(..., stacklevel=2)`, also stays. The JSON field `local_functions` lists
their names, and the code is WS212.

### Branches that change the same object

In a function that defines local functions first, a complete `if` with an
`else` can move if every branch stores into the same
input or calls a method on it, and later code needs no variable from it. The
[rule](../../wanna-split/src/splits/planner/shared_target.rs) asks for at least
eight lines, two variables that stay inside, at most three inputs and at most
three quarters of the function. The caller passes the original object, so it
sees every change. The code is WS209. It wins against a range inside of it that the
evidence speaks for, but not against one that reaches further.

### Returning a branch result or a final conversion

The JSON flag `returns_branch` tells the editor to return the helper result
directly, keeping all returns and exception handlers inside. Evidence sets
it for each range that always ends the function with a value.
`returns_or_none` also permits falling through to `None`. When a caller
starts with a known `None` default and a handled failure leaves it
untouched, `fallback_none` describes the helper's result on that path. An
ordinary return from the helper resumes the caller in this last case.

In the [version command](../../experiments/results/colin-kennedy/index.html?set=second#0beea9/caller)
the caller decides between showing and changing the version. The change
branch owns the calculation, message and conditional write. The local
replacement of `version` stays inside the operation because no later
statement reads it. The save operation is optional inside that helper.
The dry-run check still precedes the first file access.

The
[base-class lookup](../../experiments/results/colin-kennedy/index.html?set=second#05aa54/caller)
can leave the whole function before it produces a value. A search with bare
exits, a lookup, a checked fallback and a final projection can use
`success_flag`. The helper returns `False, None` on either stop and
`True, base_info` on success. The caller tests the flag before continuing.
This preserves even a successful read of `None`. The flag name avoids
parameters, existing reads, bindings and protected names. Only the dedicated
recognizer can admit this mixed exit.

An entire branch that streams results can use `yield_from`. The caller
keeps the version tests in [the platform tag generator](../../experiments/results/colin-kennedy/index.html?set=fresh#091177/caller).
Each delegated loop remains lazy. wanna-split does not turn a stream into a
list. [Each branch is judged by itself](../../wanna-split/src/splits/planner/branch_bodies/generators.rs),
so one that has to stay says nothing about the others. A branch moves if:

- It yields inside a loop, and the function is not `async`. Any kind of
  `yield` can move, as `yield from` passes on what the consumer sends.
- It never returns, gives no variable a value that the caller needs, and does
  not call the function itself.
- It has up to three inputs and at least eight lines with two names of its
  own, or five lines with four names.
- It has at most three quarters of the function's lines.

An `if a is None or b is None:` that fills in exactly these arguments can move
out of the same function. It returns all of them.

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
two branches select different inputs for one computation. wanna-split compares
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
function and at most sixteen candidate endings.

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

One recognizer groups repeated report sections. Each `print_section` owns an
empty message, heading and formatted row loop. Templates, sort keys and
option reads stay under their original branch. The
[report caller](../../experiments/results/colin-kennedy/index.html?set=rematch#report)
retains the literal separators. Another groups repeated configuration calls
on sibling receivers, keeping each receiver's action registration with its
settings. In [`pip-options`](../../experiments/cases/pip-options/source.py),
lines 9–18 set up one command and lines 19–21 the other.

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
assignment replaces the incoming value. The helper takes the old value and
returns the replacement on success. The call stays in the same block. An
exception while computing the new value leaves the caller's original binding
intact. For the recognizers, earlier assignments to inputs, augmented
assignment, tracked mutation, deletion and direct method calls on the
replaced variable rule out this case. Evidence also accepts a value that
changes along the way, unless an error could lead to code that reads it. An
unbound local read needs its binding inside the helper or the name could
resolve to a global.

In [version editing](../../experiments/results/colin-kennedy/index.html?set=rematch#bumpversion)
`edits_replacement` marks a top-level call that replaces a local followed
by conditional edits to the result. Its caller assigns back on success.
The result may share state with the argument. Changing the call, copying
the object or moving a write could change what other references observe.

wanna-split reasons about whole statements. It keeps nested calls such as
`normpath(join(...))` intact. It cannot establish the purity of arbitrary
calls. The [path checks](../../experiments/test_path_resolution.py) verify
the order and number of calls, including failures during joining and
normalization, in reviewed rewrites.

### Repeated length checks

In [`GoogleStyle.draw`](../../experiments/results/colin-kennedy/index.html#8728ed/caller)
the spacing calculation on lines 156–169 starts with an empty list,
stores an unused length, then checks the length again during iteration.
wanna-split keeps both calls in place. A length check can have effects or raise,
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

The recognizers know several ways an operation can finish without a return
value. Each needs signs of one job and work left in the caller.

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

This shape is an ordinary `for` loop with no output. Its body needs a call
whose return value is unused. The operation can include one preceding
statement that prepares a value for the loop. At least two local names must
disappear. Tracked mutations, explicit deletions and reassignments to inputs
rule out the shape, though evidence can still speak for such a loop. For the
recognizers, a handler's implicit cleanup is local when its exception name
is hidden, bound once, read only in the handler and then expired. A
parameter, a captured name or a second binding fails this check.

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

wanna-split permits one list built from local list literals. A heading and a loop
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

## How cleanly a boundary separates variables

The CLI and the evaluation runner share [one planner](../../wanna-split/src/splits/planner.rs).
Each candidate describes an interface. Its inputs, outputs, shared
mutations and control flow determine what the caller must do after
extraction. The [candidate tests](../../wanna-split/src/splits/tests.rs)
check these obligations before ranking can hide a rejected boundary.

### Confidence

Confidence measures how cleanly variables separate for an ordinary
value-producing helper. The planner uses it to classify the boundary.
It does not estimate the probability of improving a function.

- **Clean** starts at 0.75. Few values cross and several can stay private.
- **Shares variables** spans 0.5 to just below 0.75. Check each shared value.
- **Tangled** falls below 0.5. Many values cross or a shared value changes
  along the way.

A run of statements loses confidence for every input past three, every output
past one, every group of statements that shares no variables with the rest, and
every input that it changes for later code to use. It gains confidence for each
variable that moves away with it, because the original function no longer
mentions that name. The first three add to the confidence. Any others only make
up for values that cross, and never for unrelated groups of statements.
Otherwise the longest mixture would win. An input never counts as moved away. Statements that only check something and
then return or raise count as one group, because they do one thing together.

The candidate records names that may be unset on some paths. Passing an
unbound local as an argument can raise before the original conditional read.
The planner also checks the reverse case. Moving an assignment can turn a
read left in the caller into a global lookup.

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
- Recognizers trace the possibility that any `with` can suppress a failure
  before an input is bound. The evidence pass uses a separate trace that
  recognizes `suppress` and `raises` in context manager names. It also
  checks [which ranges can move](#ranges-that-can-move) before ranking.
- `while True` only ends with `break`. A `match` can match nothing unless its
  last case takes everything.

## Early returns

| Paths through the run | What the caller does | Code |
|---|---|---|
| All return, raise or reach the end of the function | Returns the result | WS205 |
| Some return, and never `None` | Returns the result if it is not `None` | WS206 |
| Some return, possibly `None` | Needs to be told whether to stop | WS207 |

A result is never `None` if the code just checked it, such as
`if url: return url`, or if it is written that way, such as `return False`. The
check has to be on a local variable. `if self.url: return self.url` does not
count, because an attribute can give a different value each time.

WS207 loses a lot of confidence, because the signal is an extra result that is
easy to get wrong. A run that returns early never moves if later code also needs
a variable from it.

`raise` needs nothing from the caller, not even a bare one in a handler.

### Branches with an outcome

wanna-split suggests a run that only sometimes returns if it is one whole branch of
an `if`. The [rule](../../wanna-split/src/splits/planner/early_results.rs) asks for
at least eight lines, two local variables that later code does not need and two exits
with a value. The condition stays in the caller. What follows decides the form:

| After the branch | In the caller | JSON |
|---|---|---|
| The function gives back `None` | `return helper(...)` | `returns_or_none` |
| More code, and the branch never returns `None` | `result = helper(...)`, then `if result is not None: return result` | `early_result` with `result` |
| More code, and the branch can return `None` | `is_done, result = helper(...)`, then `if is_done: return result` | `early_result` with `result` and `flag` |

With a flag, the helper returns `True` with each value and ends with
`return False, None`. Both names avoid everything that the function already uses.

An input that may have no value yet keeps the branch where it is. To pass it would
raise an error even if the branch never reads it. A range that the evidence speaks
for wins against a branch that it overlaps.

## What can move

Neighboring statements in the same block can move together. A `break` or
`continue` can only move with its loop. Declarations of `global` or
`nonlocal` and writes to those shared bindings stay in place. Ordinary
extractions exclude `yield`. A dedicated rule can delegate a complete
generator branch with `yield from`.

A nested function sees every later change to the variables that it uses. A run
cannot move if it would leave the nested function and a new value on different
sides. A lambda given to `sorted`, `min`, `max` or `.sort` is done when the call
is, and so is a generator given straight to a call. Neither has this limit.

When it is unclear if a variable is still needed, it is reported as needed.

A method call whose result is ignored, such as `names.add(name)`, is assumed to
change its variable. These are not noticed:

- Two variables that refer to the same object.
- A generator which outlives the call that it was given to.
- A call that never returns, such as `sys.exit()`. The code after it is assumed
  to run, which can only lower the confidence.

## Moving one line first

A suggestion never changes the order of statements. With `--allow-reordering`,
one statement inside of the block may leave it first. The
[implementation](../../wanna-split/src/splits/planner/reordering.rs) writes the
function again with the statement at the edge of the block and plans that text
from scratch. What remains has to pass every rule of an ordinary suggestion,
because the same code checks it.

Only one simple statement can move, over one or more lines. Each one that moves
is another change of order for the reader to check, and two of them could depend
on each other. Functions of more than 300 lines are left alone, because every
candidate means planning the function again.

### When a move is worth it

Count the local names, including the parameters, that the function still mentions
once every helper of the plan exists. A name is only gone if neither the
remaining lines, the line that moved nor the calls mention it. A plan with a move
has to leave fewer names than the best plan without one. If two moves leave
equally many, the one with fewer inputs and outputs wins, then the one that
passes fewer lines.

- A proven move can replace ordinary suggestions. One that needs review only
  fills lines that have none, so nobody loses a suggestion that is safe as is.
- If only the block uses what the statement makes, then it belongs to the helper.
  The planner has already judged that block as a whole.
- Plans whose helpers depend on each other, such as
  [repeated helpers](#reusing-a-helper-at-multiple-sites), stay as they are.

### When a move is safe

A moved statement trades places with one neighbor at a time. Two neighbors never
trade places if one of them binds, changes or deletes a variable that the other
uses, or if an exception handler or a `finally` could see the difference.

A move is **proven safe** if all of this is also true:

1. The statement gives plain local names a constant, another local that certainly
   has a value, or a list, tuple or dictionary of those. Python runs no other
   code for that, and it cannot fail.
2. The new names cannot hold an earlier value. Replacing one could run the
   cleanup code of an object at another time.
3. No nested function, lambda or generator shares any of the names, and none of
   them is `global` or `nonlocal`.

So the statement itself does nothing that other code could notice, and every
other statement still runs in the same order with the same values. An object
with a second name lives equally long, because nothing in between takes its first
name away. This leaves out what Python does not define or what only a debugger
sees: when it collects cycles, in which order it clears the variables of a
function that returns, and what the frame of a function looks like.

Any other assignment, import or call **needs review**, and so the limits are
tighter:

- It never passes a `return`, `raise`, `assert`, `break`, `continue` or `await`.
  Otherwise it could run when it should not, or the other way around.
- A call whose result nobody keeps is there for its effect. Nothing that does
  work trades places with one.

The same two gaps remain as for [every suggestion](#what-can-move). Two variables can
refer to the same object, and a call with a result can have effects. The reason
names the part to look at.

## Codes

The CLI identifies each suggested helper with a WS2xx code before the line
range and in the JSON `code` field. The [CLI guide](cli.md) explains how to
select or ignore these rules. WS101 and WS102 are permanently reserved.
They cannot be selected or suppressed.

| Code | Finding | What the reader does |
|---|---|---|
| WS201 | Clean | Moves the lines |
| WS202 | Shares variables | Checks each value first |
| WS203 | Tangled | Leaves it or untangles it first |
| WS204 | Checks that only raise | Moves them, and calls them as a statement |
| WS205 | Finishes the function | Moves the lines and returns the result |
| WS206 | Returns early, never `None` | Tests the result for `None` |
| WS207 | Returns early, possibly `None` | Leaves it or adds a signal |
| WS208 | Side effects | Calls the helper at the original site |
| WS209 | Input mutation | Passes the original object and preserves updates |
| WS210 | Repeated work | Calls one helper at the original sites |
| WS211 | Generator body | Delegates with `yield from` |
| WS212 | Local function | Keeps the definition with its captures |
| WS213 | Multiple outputs | Checks that the results describe one step |

The planner assigns one code to the final helper interface. It identifies
shared helpers and generators first, then special returns and checks,
closures, mutations, multiple outputs and side effects. Ordinary value
producers keep their data-flow classification. Selection happens after
ranking, so ignoring a suggestion does not invite a replacement a line
away. A suppressed parent takes its children with it. Suppressing a shared
helper at one site removes its other calls from the same plan.

A suggestion that needs [a line to move first](#moving-one-line-first) has the
code of its helper. The move does not change what the helper looks like, and
`reorder` already tells the two kinds apart.

A code never changes its meaning once it is assigned. A finding that goes away
retires its code. A new kind of finding gets the next free number.

Run `wanna-split --rules` to list the active codes and their titles.
The editor chooses each helper's name from the intended operation.
