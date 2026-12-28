# Symlinks · symlinks2

[Source](../cases/symlinks/source.py) · [Reference](../cases/symlinks/reference.py)

## Unaided

Editor `claude-haiku-5-5`

Caller matches = False. Matched 0 of 1 reference helpers with 1 generated. All groups match = False.

```python
def _bake_path(directory, path, force):
    package = finder.get_nearest_rez_package(path)
    package_root = inspection.get_packages_path_from_package(package)
    relative_path = os.path.relpath(path, package_root)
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
        raise EnvironmentError(
            'bake_from_current_environment cannot be run because you are not in a Rez environment.'
        )

    for path in paths:
        _bake_path(directory, path, force)
```

## Review · guided

Editor `claude-haiku-5-5`

```text
wanna-split: Consider these private helpers (original line numbers). Preserve behavior and evaluation order.
These ranges are evidence of related work, not required edits. Read the result from the entry point: keep policies, units, defaults and the order of effects easy to find. Give each substantial step a precise name. Simplify the implementation inside each step too. Prefer a short linear sequence over tiny helpers. Choose natural argument order and names rather than copying the interface list literally.
bake_from_current_environment
Plan 1
Lines 5-15: (directory, force, paths) -> call for side effects in place
```

Caller matches = False. Matched 0 of 1 reference helpers with 0 generated. All groups match = False.

```python
def bake_from_current_environment(directory, force=False):
    """Symlink each path in the current Rez environment into ``directory``.

    Each path keeps its location relative to its package's packages root.
    When ``force`` is true, an existing destination is removed before linking.

    Raises:
        EnvironmentError: If the process is not inside a Rez environment.
    """
    environment_paths = pather.get_paths_from_environment(os.environ.items())
    if not environment_paths:
        raise EnvironmentError('bake_from_current_environment cannot be run because you are not in a Rez environment.')

    for source_path in environment_paths:
        package = finder.get_nearest_rez_package(source_path)
        packages_root = inspection.get_packages_path_from_package(package)
        relative_path = os.path.relpath(source_path, packages_root)
        destination_path = os.path.join(directory, relative_path)
        destination_parent = os.path.dirname(destination_path)

        if not os.path.isdir(destination_parent):
            os.makedirs(destination_parent)
        if force and os.path.exists(destination_path):
            os.remove(destination_path)
        os.symlink(source_path, destination_path)
```

### A = guided, B = unaided

Judge `claude-sonnet-5-6` chose **guided**.

A keeps the whole operation in one short linear function: the environment check, then for each path, finding its package, computing its location relative to the packages root, creating the parent, optionally removing the destination and symlinking. Names such as `source_path`, `packages_root` and `destination_path` make the direction of the link clear, and the docstring states the layout rule and what `force` does. To change the replacement rule, you edit the `if force and os.path.exists(destination_path)` line in the loop. B has a tidy entry point, but `_bake_path` is a vague name that does not say it symlinks, mirrors the packages-root layout or may delete an existing destination. A reader has to open the helper and map `directory`, `path` and `force` into it to learn those decisions, including the same `force` rule, so the split saves little.

Risk reported by the judge — Both appear to preserve the original behavior and share its risks. `os.path.exists` is false for a broken symlink, so `force=True` leaves it in place and `os.symlink` then fails. `os.remove` also fails if the destination is a real directory. A failure partway through the loop leaves earlier links in place.

### A = unaided, B = guided

Judge `claude-sonnet-5-6` chose **guided**.

Both keep the same logic, order and clear names (`packages_root`/`package_root`, `relative_path`, `destination_parent`). B reads as one short linear pass: get the environment paths, fail if there are none, then for each path find its package root, mirror the relative location under `directory`, create the parent, optionally remove the existing destination, and symlink. Its docstring states the layout rule, the `force` behaviour and the error. To change the overwrite rule, you edit the `if force and os.path.exists(destination_path)` line inside the loop. A moves the per-path work, including that same rule, into `_bake_path`. The entry point becomes very short, but the name `_bake_path` says little about symlinking, mirroring the layout or removing existing files, so a reader has to follow the call and its three arguments to explain the result. The helper does group one coherent unit of work, but the navigation buys little for a function this small. B's advantage is modest.

Risk reported by the judge — Both preserve the original behaviour. With `force`, `os.path.exists` is false for a broken symlink, so it is not removed and `os.symlink` then fails. `os.remove` also fails if the destination is a real directory. A failure partway through leaves earlier links in place.
