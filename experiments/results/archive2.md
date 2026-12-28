# Archive · archive2

[Source](../cases/archive/source.py) · [Reference](../cases/archive/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 2 reference helpers with 0 generated. All groups match = False.

```python
def main(build, install):
    package_name = os.environ['REZ_BUILD_PROJECT_NAME']
    tar_directory = os.path.join(os.environ['PIP_BOY_TAR_LOCATION'], package_name)

    sub_path = convert_variant_sub_path(os.environ['REZ_BUILD_VARIANT_SUBPATH'])
    version = _get_expected_tar_version()
    tar_name = '{name}-{version}-{sub_path}.tar.gz'.format(
        name=package_name,
        version=version,
        sub_path=sub_path,
    )
    tar_path = os.path.join(tar_directory, tar_name)

    if not os.path.isfile(tar_path):
        raise EnvironmentError(
            'Cannot install package. "{tar_path}" is missing.'.format(tar_path=tar_path)
        )

    extracted_paths = _extract_all(tar_path, build)
    _delete_children(install)

    for extracted_path in extracted_paths:
        destination = os.path.join(install, os.path.basename(extracted_path))
        if os.path.isdir(extracted_path):
            shutil.copytree(extracted_path, destination)
        elif os.path.isfile(extracted_path):
            shutil.copy2(extracted_path, destination)
```

## Review · guided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
These ranges are evidence of related work, not required edits. Read the result from the entry point: keep policies, units, defaults and the order of effects easy to find. Give each substantial step a precise name. Simplify the implementation inside each step too. Prefer a short linear sequence over tiny helpers. Choose natural argument order and names rather than copying the interface list literally.
main
Plan 1
Lines 2-6: () -> tar_path
Lines 11-17: (install, paths) -> call for side effects in place
```

Caller matches = True. Matched 2 of 2 reference helpers with 2 generated. All groups match = True.

```python
def _resolve_tar_path():
    package_name = os.environ['REZ_BUILD_PROJECT_NAME']
    tar_directory = os.path.join(os.environ['PIP_BOY_TAR_LOCATION'], package_name)
    sub_path = convert_variant_sub_path(os.environ['REZ_BUILD_VARIANT_SUBPATH'])
    version = _get_expected_tar_version()
    tar_name = '{package_name}-{version}-{sub_path}.tar.gz'.format(
        package_name=package_name,
        version=version,
        sub_path=sub_path,
    )
    return os.path.join(tar_directory, tar_name)


def _copy_extracted_paths_into(install, paths):
    for path in paths:
        destination = os.path.join(install, os.path.basename(path))
        if os.path.isdir(path):
            shutil.copytree(path, destination)
        elif os.path.isfile(path):
            shutil.copy2(path, destination)


def main(build, install):
    tar_path = _resolve_tar_path()
    if not os.path.isfile(tar_path):
        raise EnvironmentError(
            'Cannot install package. "{tar_path}" is missing.'.format(tar_path=tar_path)
        )

    paths = _extract_all(tar_path, build)
    _delete_children(install)
    _copy_extracted_paths_into(install, paths)
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

Both behave the same as each other and keep the same order: build the tar path, check that it exists, extract, clear the install directory, then copy. In B, `main` shows that sequence directly. `_resolve_tar_path` holds the naming rule, so changing the `{package_name}-{version}-{sub_path}.tar.gz` pattern has an obvious place, and a reader can skip those details otherwise. The missing-file check, which raises `EnvironmentError`, stays visible in `main` before the destructive `_delete_children(install)`. `_copy_extracted_paths_into` has a clear two-argument interface that lets the reader skip the directory-versus-file branching. A is a clean linear function with good names such as `extracted_paths` and blank-line grouping, and it needs no navigation. However, its environment lookups, filename construction and copy loop all sit alongside the high-level steps, so the overall operation takes more reading to pick out. B's advantage is moderate.

Risk reported by the judge — Shared by both and inherited from the original: `_delete_children(install)` clears the destination before any copy succeeds, so a failed copy can leave a partial install. Extracted paths that are neither files nor directories are silently skipped, and paths with the same basename could collide during copying.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **guided**.

A's `main` reads as the whole operation in order: resolve the tar path, fail if it is missing, extract into `build`, clear `install`, then copy. `_resolve_tar_path` and `_copy_extracted_paths_into` have names and interfaces that let a reader skip the environment-variable handling, filename formatting and file-versus-directory copying. A naming-rule change clearly belongs in `_resolve_tar_path`, and the missing-archive failure stays visible in `main`. B is also clear and linear, with good intermediate names (`version`, `extracted_paths`) and blank lines separating the phases. However, a reader has to get through the path construction and copy loop to see the overall sequence in `main`. A's advantage is modest, since it adds only two focused jumps.

Risk reported by the judge — Both appear to preserve the original behavior and share its risks. `install` is cleared before copying, so a failed copy can leave a partial installation. Extracted paths that are neither files nor directories are silently skipped.
