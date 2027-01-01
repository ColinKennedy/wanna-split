"""Finds checks that only raise.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(package, path, suffix):
    if not package.is_valid:  # split
        raise ValueError('The package is not valid', package)
    if not suffix and not path.exists():
        raise ValueError('There is nothing to write for', path)  # split

    publish(path, suffix)
