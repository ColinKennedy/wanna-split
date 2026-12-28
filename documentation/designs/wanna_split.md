# What makes a function worth splitting?

A reader wants to know what happens when a package version changes. The
answer fits in a sentence. Build and test the current package, bump the
version, then repeat the checks and report both results. Finding the test
runner and configuring its environment take work, but a reader can understand
the sequence without knowing either detail.

Inlining those details can make the sequence hard to find even when the
function has no branches. A useful extraction gives the reader a choice.
They can follow the operation at the call site or open the helper to learn
how it works. A new name earns its place when the reader can make that
choice without first reading the helper.

## Three questions about the same function

| Question | Evidence | Who decides |
|---|---|---|
| Where does a reader spend time? | Words a person would say aloud | The optional reading-time model estimates length. |
| What has to travel with these lines? | Values and control flow across the proposed boundary | wanna-split describes the work the caller inherits. |
| What does the reader learn from the new call? | The name, its arguments and the steps around it | The person or AI revising the code judges the result. |

The distinction matters in both directions. A long list of command line
options can be easy to skim. A short workflow can bury its purpose in the
mechanics of one step. A time limit is useful for deciding where to look.
It cannot settle either case.

## Read the caller before choosing the lines

The [package bump example](../../wanna-split/tests/splitting.rs) starts with three lines
that already describe the checks.

```python
paths = arguments.additional_paths
pre_build = build(package, paths, 'pre_bump_build_path', RuntimeError)
pre_tests = run_tests(package, paths)
```

The rest of the function has a subtle obligation. If the bump fails, the
report still includes the earlier checks and says the later ones did not run.
Where the helper starts determines how much of that rule the caller owns.

```python
error = ''
post_build = 'Not run'
post_tests = 'Not run'
try:
    bump_package_file(package, arguments)
    package = finder.get_nearest_rez_package(finder.get_package_root(package))
except Exception:
    error = 'Bumping package "{}" failed.'.format(package.name)
    LOGGER.warning('Package "%s" bump failed.', package)
else:
    post_build = build(package, paths, 'post_bump_build_path', Exception)
    post_tests = run_tests(package, paths)
results = Results(pre_build, pre_tests, post_build, post_tests)
return error, results
```

| Lines moved | Consequence for the caller |
|---|---|
| Only the `try` statement including its handlers | Success keeps the original `error`. Failure keeps both original check results. All three defaults cross into the helper and all three values come back. |
| Start at `error = ''` | The helper owns the defaults. The caller still needs three values to assemble the report. |
| Also include the final two lines | The earlier checks go in. The helper constructs the report and the caller returns the complete result directly. |

The third boundary requires five inputs and a direct return. It falls
outside the planner's conservative limits. Five inputs buy something specific here. The caller can forget the failure
defaults and how the report is built. The helper assigns a new value to
`package`, but the caller still supplies the original package. Counting every
assignment as a name the caller loses would overstate the benefit.

There is still a judgment to make. If the reader needs to see that the same
checks run twice, hiding the second pair of calls obscures the comparison.
The very same split can expose the failure policy in one place and make the
overall sequence harder to see.

## How to interpret a recommendation

[Split selection](splits.md) uses local dependencies and control flow.
The CLI considers short functions too. [Reading time](reading_time.md)
remains available as a separate library measurement. The planner can
decline to recommend any split. A proposal describes what might move
together. An editor still checks the effects and chooses names.

[Self-evaluation](self_evaluation.md) checks whether the proposed ranges
recover known helpers and whether a blind judge prefers the resulting
code. These questions have different answers even on the same example.

The practical test is to read the revised caller with the helpers closed.
Can a reader tell which checks run, in what order, and what the operation
returns? A wrapper that delegates the entire question to another function
can be very short and still leave the reader with the same work.
