# Levels · levels2

[Source](../cases/levels/source.py) · [Reference](../cases/levels/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 2 reference helpers with 0 generated. All groups match = False.

```python
def _print_levels(namespace):
    """Resolve the request and print its dependency levels as a tree."""
    context = resolved_context.ResolvedContext(
        namespace.request,
        package_paths=namespace.packages_path,
    )
    if not context.success:
        message = (
            'Request + Packages path "{namespace.request} + {namespace.packages_path}" '
            'could not resolve.'
        ).format(namespace=namespace)
        raise exception.InvalidContext(message)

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

## Review · disagreement

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
These ranges are evidence of related work, not required edits. Read the result from the entry point: keep policies, units, defaults and the order of effects easy to find. Give each substantial step a precise name. Simplify the implementation inside each step too. Prefer a short linear sequence over tiny helpers. Choose natural argument order and names rather than copying the interface list literally.
_print_levels
Plan 1
Lines 2-4: (namespace) -> context
Lines 5-12: (namespace) -> query_using
```

Caller matches = True. Matched 2 of 2 reference helpers with 2 generated. All groups match = True.

```python
def _resolve_levels_context(namespace):
    context = resolved_context.ResolvedContext(namespace.request, package_paths=namespace.packages_path)
    if not context.success:
        message = 'Request + Packages path "{namespace.request} + {namespace.packages_path}" could not resolve.'
        raise exception.InvalidContext(message.format(namespace=namespace))
    return context


def _build_levels_query(namespace):
    query_using = []
    if namespace.build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('build_requires'))
    if namespace.private_build_requires:
        query_using.append(tree_accumulator.get_attribute_getter('private_build_requires'))
    if query_using:
        query_using.insert(0, tree_accumulator.get_attribute_getter('requires'))
    return query_using


def _print_levels(namespace):
    context = _resolve_levels_context(namespace)
    query_using = _build_levels_query(namespace)
    tree = tree_accumulator.collect_tree(context, query_using=query_using)
    streamer.printer('\n'.join(display_levels.get_lines(tree)))
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

B's entry point reads as four clear steps: resolve the context, build the query, collect the tree, print it. The helper names and interfaces (`namespace` in, context or query list out) let a reader skip the error-message formatting and flag handling unless they need them. A rule such as 'include `requires` first, but only when a build-requirement flag is set' has an obvious home in `_build_levels_query`, and resolution failure is isolated in `_resolve_levels_context`. A is also clear and linear: it renames the list to `query_using` from the start, removing the original's `output` alias, and it keeps the same conditional `insert(0, ...)` visible inline with no navigation. However, its multi-line error construction and query assembly sit in the main flow, so the overall operation takes slightly more reading. The advantage for B is modest, since its helpers require a jump to see the flag and failure rules.

Risk reported by the judge — none

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both keep the same behaviour and order: resolve the context, raise InvalidContext if resolution fails, build the getter list, collect the tree, then print. B does this as one linear function, with blank lines separating resolve, query construction and output. The important rule, that 'requires' is prepended only when build_requires or private_build_requires was selected, is visible in place at the `if query_using:` block in _print_levels, so changing it needs no navigation. A's entry point is a clean four-step outline, and _resolve_levels_context has a useful name that lets a reader skip the failure handling. However, _build_levels_query hides the main decision: the name does not say that 'requires' is conditional, or that the query may be empty, so a maintainer has to open it anyway. Each A helper also has a single caller and passes the whole namespace, which adds indirection for little gain on a function this short. The preference for B is modest.

Risk reported by the judge — Neither rewrite changes behaviour relative to the original. In both, when neither build flag is set, collect_tree receives an empty query_using list and 'requires' is not added. This is inherited from the original, and whether it shows the default requirements depends on how collect_tree treats an empty list.
