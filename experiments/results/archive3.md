# Archive · archive3

[Source](../cases/archive/source.py) · [Reference](../cases/archive/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 2 reference helpers with 0 generated. All groups match = False.

```python
def main(build, install):
    package_name = os.environ['REZ_BUILD_PROJECT_NAME']
    tar_directory = os.path.join(os.environ['PIP_BOY_TAR_LOCATION'], package_name)
    sub_path = convert_variant_sub_path(os.environ['REZ_BUILD_VARIANT_SUBPATH'])
    tar_version = _get_expected_tar_version()
    tar_name = '{}-{}-{}.tar.gz'.format(package_name, tar_version, sub_path)
    tar_path = os.path.join(tar_directory, tar_name)

    if not os.path.isfile(tar_path):
        raise EnvironmentError('Cannot install package. "{}" is missing.'.format(tar_path))

    extracted_paths = _extract_all(tar_path, build)
    _delete_children(install)

    for path in extracted_paths:
        destination = os.path.join(install, os.path.basename(path))
        if os.path.isdir(path):
            shutil.copytree(path, destination)
        elif os.path.isfile(path):
            shutil.copy2(path, destination)
```

## Outline · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Try outlining each range below as one private function. Keep the remaining workflow together in the caller. Give each call a specific verb and object so the reader knows its result, rule or side effect without opening it. Choose descriptive names for intermediate results. Keep the order of arguments consistent with the caller. Avoid further splitting and preserve useful explanations. Leave a range inline if extraction obscures the decision.
main
Plan 1
Lines 2-6: () -> tar_path
Lines 11-17: (install, paths) -> call for side effects in place
```

Caller matches = True. Matched 2 of 2 reference helpers with 2 generated. All groups match = True.

```python
def _resolve_tar_path():
    """Return the path of the package tarball for the current build variant."""
    package_name = os.environ['REZ_BUILD_PROJECT_NAME']
    tar_directory = os.path.join(os.environ['PIP_BOY_TAR_LOCATION'], package_name)
    sub_path = convert_variant_sub_path(os.environ['REZ_BUILD_VARIANT_SUBPATH'])
    tar_name = '{package_name}-{version}-{sub_path}.tar.gz'.format(package_name=package_name, version=_get_expected_tar_version(), sub_path=sub_path)
    return os.path.join(tar_directory, tar_name)


def _copy_extracted_paths(install, paths):
    """Copy each extracted file or directory into the install directory."""
    directory = install
    for path in paths:
        destination = os.path.join(directory, os.path.basename(path))
        if os.path.isdir(path):
            shutil.copytree(path, destination)
        elif os.path.isfile(path):
            shutil.copy2(path, destination)


def main(build, install):
    tar_path = _resolve_tar_path()
    if not os.path.isfile(tar_path):
        raise EnvironmentError('Cannot install package. "{tar_path}" is missing.'.format(tar_path=tar_path))
    paths = _extract_all(tar_path, build)
    _delete_children(install)
    _copy_extracted_paths(install, paths)
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

A reads as one linear function that shows the whole sequence in order: build the tar path, check it exists, extract, clear the install directory, copy. Naming `tar_version` separately and using a short format call make the filename rule easy to find and change in `main`. It also renames `paths` to `extracted_paths` and drops the redundant `directory = install` alias. B's `_resolve_tar_path` is a reasonably focused helper that lets the entry point skip the naming details, but changing the filename rule then means following a call, and it keeps the long, repetitive format line. B's `_copy_extracted_paths` moves a short loop out of view and carries over the pointless `directory = install` alias. The important decision that only files and directories are copied, and anything else is silently skipped, is visible directly in A's `main` but hidden inside the helper in B.

Risk reported by the judge — Both keep the original behavior: `_delete_children(install)` empties the install directory before copying, so a failed copy leaves a partial install. Extracted paths that are neither a file nor a directory are silently skipped. Neither rewrite introduces a new behavioral change.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

B reads as one short linear sequence in `main`: build the tarball name, fail if it is missing, extract, clear `install`, then copy each item. Naming `tar_version` and `extracted_paths` makes the intermediate steps clearer, positional `{}` formatting removes the repetitive keyword mapping, and dropping the `directory = install` alias removes a needless indirection. A naming rule such as the `{name}-{version}-{subpath}.tar.gz` pattern can be changed directly where `tar_name` is built in `main`. A's `_resolve_tar_path` is a reasonably focused helper that lets a reader skip the naming details. However, `_copy_extracted_paths` wraps a small loop, keeps the redundant `directory = install` alias and the verbose format call, and has a docstring that doesn't mention that entries which are neither files nor directories are silently skipped. That decision is visible inline in B, whereas in A it requires following a call. The gain from A's helpers is modest and does not outweigh B's clearer linear flow.

Risk reported by the judge — Both preserve the original behaviour and share its risks. `install` is emptied before copying, so a failed copy can leave a partial installation. Extracted paths that are neither files nor directories are silently ignored.
