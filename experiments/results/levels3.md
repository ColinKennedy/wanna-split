# Levels · levels3

[Source](../cases/levels/source.py) · [Reference](../cases/levels/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 2 reference helpers with 0 generated. All groups match = False.

```python
def _print_levels(namespace):
    context = resolved_context.ResolvedContext(
        namespace.request,
        package_paths=namespace.packages_path,
    )
    if not context.success:
        raise exception.InvalidContext(
            'Request + Packages path "{namespace.request} + {namespace.packages_path}" '
            'could not resolve.'.format(namespace=namespace)
        )

    query_using = []
    if namespace.build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('build_requires'))
    if namespace.private_build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('private_build_requires'))
    if query_using:
        query_using.insert(0, tree_accumulator.get_attribute_getter('requires'))

    tree = tree_accumulator.collect_tree(context, query_using=query_using)
    streamer.printer('\n'.join(display_levels.get_lines(tree)))
```

## Outline · guided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Try outlining each range below as one private function. Keep the remaining workflow together in the caller. Give each call a specific verb and object so the reader knows its result, rule or side effect without opening it. Choose descriptive names for intermediate results. Keep the order of arguments consistent with the caller. Avoid further splitting and preserve useful explanations. Leave a range inline if extraction obscures the decision.
_print_levels
Plan 1
Lines 2-4: (namespace) -> context
Lines 5-12: (namespace) -> query_using
```

Caller matches = True. Matched 2 of 2 reference helpers with 2 generated. All groups match = True.

```python
def _resolve_context(namespace):
    # Resolve the request against the package paths; fail early if it does not resolve.
    context = resolved_context.ResolvedContext(namespace.request, package_paths=namespace.packages_path)
    if not context.success:
        raise exception.InvalidContext('Request + Packages path "{namespace.request} + {namespace.packages_path}" could not resolve.'.format(namespace=namespace))
    return context


def _collect_query_attributes(namespace):
    # Build the attribute getters to query. 'requires' is added first whenever any build requirements are requested.
    query_using = []
    if namespace.build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('build_requires'))
    if namespace.private_build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('private_build_requires'))
    if query_using:
        query_using.insert(0, tree_accumulator.get_attribute_getter('requires'))
    return query_using


def _print_levels(namespace):
    context = _resolve_context(namespace)
    query_using = _collect_query_attributes(namespace)
    tree = tree_accumulator.collect_tree(context, query_using=query_using)
    streamer.printer('\n'.join(display_levels.get_lines(tree)))
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **guided**.

A's `_print_levels` shows the whole sequence at once: resolve the context, choose the query attributes, collect the tree, print the lines. The helper names and simple return values let a reader skip the resolution and error-message details. The rule that 'requires' is prepended only when a build-requirement flag is set is easy to locate and change in `_collect_query_attributes`, where a comment also states it. B is a clear linear function, with blank lines separating the same three phases and the same rule written just before `collect_tree`. It needs no navigation, but a reader must go through the construction, error formatting and flag checks to get the overview. A's advantage is modest, and its comments largely repeat what the code says.

Risk reported by the judge — none

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

B's `_print_levels` reads as four clear steps (resolve, choose attributes, collect tree, print). `_resolve_context` and `_collect_query_attributes` each do one job, with simple inputs and outputs, so a reader can skip the resolution error text or the getter setup until needed. The rule that `requires` is prepended only when a build-requirement flag adds something is in `_collect_query_attributes` (`if query_using: query_using.insert(0, ...)`), where a maintainer would change it. A is also clear and linear: it replaces the original's `output`/`query_using` alias with a single well-named list, keeps the same rule in view without any navigation, and wraps the long lines more readably than B. B's advantage is modest: it separates validation and option handling from the main flow, though its comments are long and partly repeat the code.

Risk reported by the judge — none
