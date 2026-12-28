# Where does dependency resolution belong?

The [public function](../cases/links/source.py) checks the configuration,
collects documentation links and merges them into the existing mappings.
Only the collection step needs the resolved packages. The caller can
hand off the entire job and still let a maintainer find the lookup rule
in a short helper.

```python
def _collect_dependency_documentation_links(package):
    dependencies = _find_rez_dependencies(package.requires or [])
    return _find_documentation_links(dependencies)
```

These tests use the [revised rubric](../judge-v2.md). They are separate
from the [16 regraded pairs](regrade.md). Every candidate matches the
reference in the [eight mocked scenarios](../check_rez.py).

## Is the extra level worth it?

The [two original rewrites](links3.md) put the two loops in one helper
or call two helpers directly from the public function. For a controlled
third version, Haiku received those rewrites and the explicit instruction
to combine the first version's public function with the second version's
two private functions using the body above. This tests a specific layout.
The normal editor experiment below gives no example solution.

Sonnet compares the combined version with each original in both orders.
The table names the overall winner in each order.

| Alternative | Nested version shown first | Nested version shown second |
| --- | --- | --- |
| One helper with both loops | Nested | Tie |
| Two calls from the public function | Two calls from the public function | Nested |

The first comparison holds the public function fixed. Both votes tie on
following it. One favors a dedicated place to change finder precedence.
The other judges that benefit comparable to the extra navigation.
The second comparison holds the two inner functions fixed. One vote
values locating the finder directly from the caller. The other values
being able to skip the dependency set. Neither comparison has a
consistent overall winner.

<details>
<summary>Complete controlled version</summary>

```python
def _collect_dependency_documentation_links(package):
    dependencies = _find_rez_dependencies(package.requires or [])
    return _find_documentation_links(dependencies)


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    links = _collect_dependency_documentation_links(package)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing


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

</details>

## Can an editor follow the suggested hierarchy?

All three trials use the same [inlined source](../cases/links/source.py)
and the [shared Rez editing instructions](pilot.md#shared-editing-instructions)
starting with `revise this function for readability`. Each trial uses a fresh
unaided rewrite. Only the guided request includes the wanna-split text. The
suggested outer operation spans lines 5–21. Its optional stages cover
lines 5–12 and 13–20.

| Display | Where the package set appears | Overall votes against that trial's baseline |
| --- | --- | --- |
| Indented ranges, innermost first | Public function | Guided twice |
| Indented ranges, outer operation first | Public function | Guided twice |
| Separate sections for each caller | Private collection helper | Guided twice |

Only the third rewrite keeps the handoff private. Each trial uses one
editor sample on the same function. The votes compare each version
with its own baseline, so these results cannot rank the three displays
or establish that a section heading caused a different edit.

To try the current display on a new pair, use a fresh directory.

```powershell
cargo run -p wanna-split-eval -- --case experiments/cases/links --model haiku --styles deep --out runs/links-new
```

Inspect both Python files in `runs/links-new/review` before running the
checks, which execute them locally. Judge only after the checks pass.

```powershell
python -B experiments/check_rez.py links runs/links-new
cargo run -p wanna-split-eval --bin judge -- runs/links-new --model sonnet --reverse
```

### Separate sections for each caller

#### With wanna-split

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
Consider the outer operation first. Its caller sees one call for the entire range. Further splits are optional and belong inside that operation. If you skip a parent, skip its children.
get_missing_intersphinx_mappings
Plan 1
Calls in get_missing_intersphinx_mappings
Lines 5-21: (package) -> links
  Keep internal: dependency, documentation, finder, finders, output, packages, requirement, requirements
Inside the private helper for lines 5-21 only
  Keep packages in this helper. Pass these values between its steps here.
  Lines 5-12: (package) -> packages
    Keep internal: requirement, requirements
  Lines 13-20: (packages) -> output
    Keep internal: documentation, finder, finders
```

```python
def _find_dependency_packages(package):
    requirements = package.requires or []
    packages = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            packages.add(dependency)
            continue
        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)
    return packages


def _find_documentation_for_packages(packages):
    output = dict()
    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    for dependency in packages:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                output[dependency.name] = (documentation, None)
                break
    return output


def _find_dependency_documentation_links(package):
    packages = _find_dependency_packages(package)
    return _find_documentation_for_packages(packages)


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    links = _find_dependency_documentation_links(package)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing
```

#### Unaided

Editor `claude-haiku-5-5`

```python
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    package_root = os.path.dirname(package.filepath)

    if sphinx_files_must_exist and _is_conf_file_missing(package_root):
        raise exceptions.SphinxFileMissing(
            'conf.py is missing. Either set sphinx_files_must_exist to False '
            'or create a conf.py to continue.'
        )

    requirements = package.requires or []

    dependencies = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            dependencies.add(dependency)
            continue

        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    documentation_finders = [
        url_help.find_package_documentation,
        url_help.find_api_documentation,
    ]

    found_links = {}
    for dependency in dependencies:
        for find_documentation in documentation_finders:
            documentation = find_documentation(dependency)
            if documentation:
                found_links[dependency.name] = (documentation, None)
                break

    existing_links = get_existing_intersphinx_links(package_root)
    existing_links.update(found_links)

    return existing_links
```

#### Overall verdicts

- With wanna-split shown first, A has a meaningfully clearer entry point and gives the finder rule a well-bounded home. Its extra forwarding helper adds a small navigation cost that does not outweigh those gains.
- With wanna-split shown second, B has a meaningful advantage in following the caller, since the override precedence stays visible while cohesive lookup details move behind an accurate name. The cost is some navigation through a thin intermediate helper when changing a lookup rule, which does not outweigh the clearer entry point.

<details>
<summary>Earlier trial with the outer operation first</summary>

### Indented ranges, outer operation first

#### With wanna-split

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
Consider the outer operation first. Keep its intermediate values inside it. Indented ranges are optional steps within that helper. Only split them further if it improves the helper itself. If you skip a parent, skip its children.
get_missing_intersphinx_mappings
Plan 1
Lines 5-21: (package) -> links
  Keep internal: dependency, documentation, finder, finders, output, packages, requirement, requirements
  Lines 5-12: (package) -> packages
    Keep internal: requirement, requirements
  Lines 13-20: (packages) -> output
    Keep internal: documentation, finder, finders
```

```python
def _get_dependency_packages(package):
    requirements = package.requires or []
    packages = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            packages.add(dependency)
            continue
        _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)
    return packages


def _find_documentation_links(packages):
    output = dict()
    finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    for dependency in packages:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                output[dependency.name] = (documentation, None)
                break
    return output


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    packages = _get_dependency_packages(package)
    links = _find_documentation_links(packages)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing
```

#### Unaided

Editor `claude-haiku-5-5`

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
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            dependencies.add(dependency)
        else:
            _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    documentation_finders = [url_help.find_package_documentation, url_help.find_api_documentation]
    output = {}
    for dependency in dependencies:
        for find_documentation in documentation_finders:
            documentation = find_documentation(dependency)
            if documentation:
                output[dependency.name] = (documentation, None)
                break

    existing = get_existing_intersphinx_links(root)
    existing.update(output)
    return existing
```

#### Overall verdicts

- With wanna-split shown first, A gives a clearly shorter account of the operation at the entry point, with two cohesive helpers that have simple inputs and outputs. Changing a rule costs about the same in either version, so A's caller advantage decides it.
- With wanna-split shown second, B gives a clearly shorter account of the operation at the entry point, with helpers that each own one cohesive step and have simple inputs and outputs. A's clearer names (`dependencies`, `find_documentation`) and `if/else` are modest local gains that do not outweigh having the resolution and search mechanics inline.

</details>

<details>
<summary>Earlier trial with the innermost operation first</summary>

### Indented ranges, innermost first

#### With wanna-split

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Let the caller describe the steps and final decision. Name each helper for the result or rule it owns. Skip any split that adds indirection without clarifying the caller.
Indented ranges are optional helpers inside the parent. Extract innermost first.
get_missing_intersphinx_mappings
Plan 1
Lines 5-21: (package) -> links
  Keep internal: dependency, documentation, finder, finders, output, packages, requirement, requirements
  Lines 5-12: (package) -> packages
    Keep internal: requirement, requirements
  Lines 13-20: (packages) -> output
    Keep internal: documentation, finder, finders
```

```python
def _find_rez_dependencies(package):
    requirements = package.requires or []
    dependencies = set()
    for requirement in requirements:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            dependencies.add(dependency)
            continue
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


def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)
    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing('conf.py is missing. Either set sphinx_files_must_exist to False or create a conf.py to continue.')
    dependencies = _find_rez_dependencies(package)
    links = _find_documentation_links(dependencies)
    existing = get_existing_intersphinx_links(root)
    existing.update(links)
    return existing
```

#### Unaided

Editor `claude-haiku-5-5`

```python
def get_missing_intersphinx_mappings(package, sphinx_files_must_exist=False):
    root = os.path.dirname(package.filepath)

    if sphinx_files_must_exist and _is_conf_file_missing(root):
        raise exceptions.SphinxFileMissing(
            'conf.py is missing. Either set sphinx_files_must_exist to False '
            'or create a conf.py to continue.'
        )

    dependencies = set()
    for requirement in package.requires or []:
        dependency = packages_.get_latest_package(requirement.name, range_=requirement.range_)
        if dependency:
            dependencies.add(dependency)
        else:
            _LOGGER.warning('No Rez package was found for requirement "%s".', requirement)

    output = {}
    finders = (url_help.find_package_documentation, url_help.find_api_documentation)
    for dependency in dependencies:
        for finder in finders:
            documentation = finder(dependency)
            if documentation:
                output[dependency.name] = (documentation, None)
                break

    existing = get_existing_intersphinx_links(root)
    existing.update(output)
    return existing
```

#### Overall verdicts

- With wanna-split shown first, A has a meaningful advantage at the entry point, with two cohesive helpers that have plain inputs and outputs and need no coordination beyond passing `dependencies` along. Changing the lookup rule is about equally easy in both.
- With wanna-split shown second, B has a meaningful advantage at the entry point because its two helpers each own a cohesive step with simple inputs and outputs. The cost is that skipped requirements, logged as warnings, and finder precedence are no longer visible in the caller, but neither needs coordination there.

</details>
