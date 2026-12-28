# Links · links3

[Source](../cases/links/source.py) · [Reference](../cases/links/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = True. Matched 0 of 1 reference helpers with 2 generated. All groups match = False.

```python
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)

    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing(
            'conf.py is missing. Either set sphinx_files_must_exist to False '
            'or create a conf.py to continue.'
        )

    dependencies = _find_rez_dependencies(package.requires or [])
    documentation_links = _find_documentation_links(dependencies)

    existing_links = get_existing_intersphinx_links(root)
    existing_links.update(documentation_links)

    return existing_links


def _find_rez_dependencies(requirements):
    dependencies = set()

    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)

        if dependency:
            dependencies.add(dependency)
        else:
            _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    return dependencies


def _find_documentation_links(dependencies):
    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    links = dict()

    for dependency in dependencies:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                links[dependency.name] = (documentation, None)
                break

    return links
```

## Outline · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Try outlining each range below as one private function. Keep the remaining workflow together in the caller. Give each call a specific verb and object so the reader knows its result, rule or side effect without opening it. Choose descriptive names for intermediate results. Keep the order of arguments consistent with the caller. Avoid further splitting and preserve useful explanations. Leave a range inline if extraction obscures the decision.
get_missing_intersphinx_mappings
Plan 1
Lines 5-21: (package) -> links
```

Caller matches = True. Matched 1 of 1 reference helpers with 1 generated. All groups match = True.

```python
def _collect_dependency_documentation_links(package):
    requirements = package.requires or []
    packages = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            packages.add(dependency)
            continue
        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)
    links = dict()
    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    for dependency in packages:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                links[dependency.name] = (documentation, None)
                break
    return links


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    links = _collect_dependency_documentation_links(package)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both versions keep the same behavior and leave the conf.py precondition visible in the entry point. B's entry point reads as a clear sequence: check conf.py, resolve dependencies with `_find_rez_dependencies`, find links with `_find_documentation_links`, then merge over the existing links. The missing-package warning lives in the resolver, and the finder precedence (package documentation before API documentation, first hit wins) is isolated in `_find_documentation_links`. Each helper has a narrow interface and a name that lets a reader skip its details. The explicit `existing_links.update(documentation_links)` shows that newly found links override existing ones. A's single helper, `_collect_dependency_documentation_links`, combines requirement resolution, warning side effects and documentation lookup in one block, so a reader must go through both loops to find either rule. Its name also does not suggest that it resolves Rez packages or logs warnings. A does need one fewer jump, but B's split is worth the small navigation cost.

Risk reported by the judge — No behavior change from the original in either version. Both inherit that dependencies are iterated from a set, so if two entries share a name, which link wins could depend on iteration order. Despite the function name, both also return all existing links merged with the new ones, not only the missing ones.

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

Both preserve the same logic. A's entry point reads as a clear sequence: validate conf.py, resolve Rez dependencies with `_find_rez_dependencies`, find links with `_find_documentation_links`, then merge them over the existing ones. Each helper has one job and a narrow interface. For example, the finder precedence (package documentation before API documentation, first hit wins) is easy to locate and change in `_find_documentation_links`, and the missing-package warning sits in `_find_rez_dependencies`. B's single helper, `_collect_dependency_documentation_links`, takes the whole package and combines dependency resolution, warning and URL lookup. A reader must get through both loops to follow either concern, and the entry point hides the intermediate dependency step. B's long one-line raise is also slightly harder to scan. The override rule, where new links replace existing ones through `existing.update(links)`, is equally visible in both.

Risk reported by the judge — none
