# Can the caller forget how to use an argument?

In the [original loss](holdout.html#rez-expand-paths/revealed), wanna-split found
file discovery and missed relative-path resolution. The
[current planner](../../documentation/designs/splits.md#parameters-the-caller-only-passes-through)
finds both. The two checks and the calculation use `fallback` exclusively
within [lines 21–33](../holdout/rez/expand-paths/source.py#L21-L33).
The incoming and resolved paths share a name. No local names disappear.

**The new range helped Haiku find the operation.** Whether extra wording
helps is unclear. These trials use one known loss and a short comparison
case. They contribute no votes to the [40-function study](holdout.md).
The [complete record](forwarding.json) includes prompts, candidate modules,
check counts, failed submissions and anonymous judgments.

## Trial 1, with the common caller docstring omitted

### Unaided

```python
def expand_paths(path, fallback=""):
    if not os.path.isabs(path):
        if not fallback:
            raise ValueError(
                'Path "{path}" cannot be relative if no fallback is given.'.format(
                    path=path
                )
            )

        if not os.path.isdir(fallback):
            raise ValueError(
                'Text "{fallback}" is not a directory.'.format(fallback=fallback)
            )

        path = os.path.normpath(os.path.join(fallback, path))

    if not os.path.exists(path):
        raise ValueError('Path "{path}" is not a file or folder.'.format(path=path))

    if os.path.isfile(path):
        return {path}

    python_files = set()

    for root, _, filenames in os.walk(path):
        for filename in filenames:
            if filename.endswith(".py"):
                python_files.add(os.path.join(root, filename))

    return python_files
```

### Current Review advice

```python
def expand_paths(path, fallback=""):
    if not os.path.isabs(path):
        path = _resolve_relative_path(path, fallback)

    if not os.path.exists(path):
        raise ValueError('Path "{path}" is not a file or folder.'.format(path=path))

    if os.path.isfile(path):
        return {path}

    return _collect_python_files(path)
```

Sonnet preferred the second caller in both orders. A reader can see when the
fallback matters, that every path must exist and that a directly supplied
file bypasses the directory's extension filter. One implementation vote
favored the helper and the other tied.

## How the recommendation changed the edit

Each trial gives four fresh Claude Haiku 5.5 sessions the same
`revise this function for readability` request, source, constraints and
return format in shuffled order. The previous Review prompt lists only
lines 41–46. The range condition adds only the new line for 21–33 to
that prompt. Current Review also adds the two indented lines below.

```text
Lines 21-33: (fallback, path) -> path
  Keep the checks on fallback and the calculation they protect together in one helper. The caller only passes fallback through.
  In the same block, pass in path and assign the result back to path. Preserve the order and number of calls.
Lines 41-46: (path) -> output
```

| Request | Resolution in a helper, all attempts | Exact 21–33 boundary, passing edits | Trial 1 vs unaided | Trial 3 vs unaided |
| --- | ---: | ---: | --- | --- |
| Unaided | 2/3 | 1/2 | — | — |
| Previous Review | 0/3 | 0/3 | Tie | Loss |
| Add the range | 3/3 | 2/3 | Win | Tie |
| Current Review | 3/3 | 1/2 | Win | Split vote |

In trial 1 the range condition moves the absolute-path decision into a
helper and omits the leading underscores on both new functions. In trial
3 current Review also moves that decision. Its docstring promises an
absolute path even though a relative fallback can yield a relative result.
The two valid overall votes in that comparison are a tie and a guided win.
Following the exact boundary and improving readability are separate tests.

In trial 2 the unaided and current Review edits both add `import os`
despite the shared instruction. The interface check rejects both. There
is no passing baseline for that trial. The other ten submissions pass all
eight [existing scenarios](../holdout/rez/checks.py) and all ten
[call traces](../test_path_resolution.py). The traces cover the same
eight inputs plus errors at the join and normalization calls. They catch
skipped or duplicated calls even when the returned paths match.

Claude Sonnet 5.6 receives the [on-disk rubric](../judge-v2.md), original
source and complete anonymous edits in both orders. Two judge responses
for current Review in trial 3 omit the required overall verdict. The
report uses the one valid response for each order across two attempts.
The prompts in each order match exactly. Both incomplete responses stay
in the record.

An earlier [pilot](forwarding.json) used both ranges and instructions
about passing and reassigning inputs without explaining the connection
between the checks and the calculation. Both edits pass the traces.
The guided editor leaves both operations inline, the unaided editor
extracts both, and both votes favor unaided. This pilot uses different
wording and stays separate from the three trials.

## When the operation is already easy to follow

In CPython 3.13.17's `http.cookiejar.request_host` the request provides
a URL, then a header if the URL has no host. A more permissive planner
suggested extracting these three statements because they use `request`
twice and hide `url`. Review left the lookup inline and tied unaided.
Outline produced `_get_host_from_url_or_host_header`. The two votes were
a tie and a preference for unaided. All four edits
pass nine scenarios checking results, failures and the order of URL
lookup, parsing, header access and port removal. The
[CPython license](../holdout/stdlib/LICENSE.txt) covers the excerpt.

Two uses now help rank an existing candidate. For a parameter to justify
an ordinary helper with only one hidden local, it must occur in three
different statements. wanna-split stays silent on this host lookup.

## Coverage check

Allowing a final reassignment alone changed no top plan in the seven pilot
and 40 evaluated examples. Adding the parameter evidence changed only
`expand_paths`. The complete change affected three top plans in 212 Rez
Python files at `33d13d42` outside test directories and eight in 545
CPython 3.13.17 library files. The source collections overlap the examples.
These are comparisons of ranges, without an independent readability grade
for each change.
