# Symlinks · symlinks3

[Source](../cases/symlinks/source.py) · [Reference](../cases/symlinks/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 1 reference helpers with 0 generated. All groups match = False.

```python
def bake_from_current_environment(directory, force=False):
    environment_items = os.environ.items()
    paths = pather.get_paths_from_environment(environment_items)

    if not paths:
        raise EnvironmentError(
            'bake_from_current_environment cannot be run because you are not in a Rez environment.'
        )

    for path in paths:
        package = finder.get_nearest_rez_package(path)
        packages_root = inspection.get_packages_path_from_package(package)

        relative_directory = os.path.relpath(path, packages_root)
        destination_directory = os.path.join(directory, relative_directory)
        destination_root = os.path.dirname(destination_directory)

        if not os.path.isdir(destination_root):
            os.makedirs(destination_root)

        if force and os.path.exists(destination_directory):
            os.remove(destination_directory)

        os.symlink(path, destination_directory)
```

## Outline · unaided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
Try outlining each range below as one private function. Keep the remaining workflow together in the caller. Give each call a specific verb and object so the reader knows its result, rule or side effect without opening it. Choose descriptive names for intermediate results. Keep the order of arguments consistent with the caller. Avoid further splitting and preserve useful explanations. Leave a range inline if extraction obscures the decision.
bake_from_current_environment
Plan 1
Lines 5-15: (directory, force, paths) -> call for side effects in place
```

Caller matches = True. Matched 1 of 1 reference helpers with 1 generated. All groups match = True.

```python
def _symlink_environment_paths(directory, force, paths):
    # Mirror each environment path under `directory`, preserving its layout relative to its package root.
    for path in paths:
        package = finder.get_nearest_rez_package(path)
        packages_root = inspection.get_packages_path_from_package(package)
        relative_path = os.path.relpath(path, packages_root)
        destination_path = os.path.join(directory, relative_path)
        destination_parent = os.path.dirname(destination_path)
        if not os.path.isdir(destination_parent):
            os.makedirs(destination_parent)
        if force and os.path.exists(destination_path):
            os.remove(destination_path)
        os.symlink(path, destination_path)


def bake_from_current_environment(directory, force=False):
    paths = pather.get_paths_from_environment(os.environ.items())
    if not paths:
        raise EnvironmentError('bake_from_current_environment cannot be run because you are not in a Rez environment.')
    _symlink_environment_paths(directory, force, paths)
```

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **unaided**.

A keeps the whole operation in one short linear function: find the environment paths, fail if there are none, then for each path derive its package-relative destination, create the parent, optionally remove the existing entry, and symlink. The blank lines separate these steps, and `packages_root` is clearer than the original `root`. A maintainer changing the overwrite rule finds `if force and os.path.exists(destination_directory)` directly in the entry point. B has clearer names (`destination_path`, `destination_parent` versus A's `destination_directory`, `destination_root`) and a helpful comment about preserving layout. However, its `_symlink_environment_paths` helper holds nearly all the behavior and takes `directory`, `force` and `paths` straight through. The reader must follow the call to learn the layout and overwrite rules, and the split hides little. A's direct flow slightly outweighs B's better naming.

Risk reported by the judge — Both keep the original behavior and share its risks. With `force`, `os.path.exists` is False for a broken symlink, so it is not removed and `os.symlink` fails. `os.remove` also fails if the destination is a real directory. A failure partway through the loop leaves a partially baked destination.

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **unaided**.

Both keep the same logic and ordering: read paths from the environment, raise EnvironmentError if there are none, then for each path find its package root, compute the relative location, create the parent, optionally remove an existing destination, and symlink. B keeps this in one linear function, so every rule is visible from the entry point. For example, the overwrite rule `if force and os.path.exists(destination_directory)` sits directly above the symlink call. Blank lines separate discovering paths, the guard, computing the destination and changing the filesystem, and `packages_root` is clearer than the original `root`. A moves the loop into `_symlink_environment_paths`, which has good local names (`destination_path`, `destination_parent`) and a helpful comment about preserving layout. However, its name does not say that it removes existing destinations under `force` or preserves relative layout, so a reader still has to open it to find the force rule. It also takes an oddly ordered `(directory, force, paths)` argument list. That extra navigation buys little for a single short caller, although A's naming inside the loop is slightly more accurate than B's `destination_directory` and `destination_root`.

Risk reported by the judge — Shared by both and inherited from the original: with force=True, os.remove fails if the destination is a real directory. os.path.exists returns False for a broken symlink, so it is not removed and os.symlink then fails. A failure partway through the loop leaves a partially baked directory.
