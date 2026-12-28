# Links · links2

[Source](../cases/links/source.py) · [Reference](../cases/links/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 1 reference helpers with 0 generated. All groups match = False.

```python
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)

    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing(
            'conf.py is missing. Either set sphinx_files_must_exist to False '
            'or create a conf.py to continue.'
        )

    requirements = package.requires or []
    dependencies = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(
            requirement.name,
            range_=requirement.range_,
        )
        if dependency:
            dependencies.add(dependency)
        else:
            _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    documentation_finders = [
        url_help.find_package_documentation,
        url_help.find_api_documentation,
    ]
    documentation_links = dict()
    for dependency in dependencies:
        for find_documentation in documentation_finders:
            documentation = find_documentation(dependency)
            if documentation:
                documentation_links[dependency.name] = (documentation, None)
                break

    existing_links = get_existing_intersphinx_links(root)
    existing_links.update(documentation_links)
    return existing_links
```

## Review · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
These ranges are evidence of related work, not required edits. Read the result from the entry point: keep policies, units, defaults and the order of effects easy to find. Give each substantial step a precise name. Simplify the implementation inside each step too. Prefer a short linear sequence over tiny helpers. Choose natural argument order and names rather than copying the interface list literally.
get_missing_intersphinx_mappings
Plan 1
Lines 5-21: (package) -> links
```

Caller matches = False. Matched 0 of 1 reference helpers with 0 generated. All groups match = False.

```python
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing(
            'conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.'
        )

    dependencies = set()
    for requirement in package.requires or []:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            dependencies.add(dependency)
        else:
            _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    links = dict()
    for dependency in dependencies:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                links[dependency.name] = (documentation, None)
                break

    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

Both are the same linear function: check conf.py, resolve requirements (warning on unresolved ones), find a documentation link per dependency, then merge over the existing links. In both, the precedence rule (package documentation before API documentation, first hit wins) is easy to find in the finder list and `break`. A is slightly easier to follow because its names carry more intent: `documentation_finders`, `find_documentation`, `documentation_links` and `existing_links` say what each value is, while B's `finders`, `links` and `existing` need more context from the surrounding code. A's separate `requirements` variable adds little, and B's inline `package.requires or []` is a bit tighter, but that matters less than the clearer naming in the discovery and merge steps.

Risk reported by the judge — No behavior change from the original in either version. Both inherit one possible surprise: `update()` lets newly discovered links overwrite existing intersphinx entries with the same key, despite the function name saying it gets 'missing' mappings.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both are clear linear functions with identical structure and behavior: check conf.py, resolve requirements into a set of packages (warning on misses), take the first documentation hit with package docs preferred over API docs, then overlay the results on the existing links. In both, that precedence rule is changed in the finder list, and `existing.update` / `existing_links.update` is where new links override existing ones. B's names convey intent slightly better: `documentation_finders`, `find_documentation`, `documentation_links` and `existing_links` make the final merge and the inner loop readable without looking back, whereas A's `finders`, `finder`, `links` and `existing` are a bit vaguer. A is more compact, and B's vertical wrapping of the call and list adds a little bulk, so B's advantage is modest.

Risk reported by the judge — Both keep the original's behavior. Iterating over a set means that if two resolved packages share a name (for example, different versions from repeated requirements), which documentation link wins may not be deterministic. Newly found links also silently override existing intersphinx entries with the same key.
