"""Needs no old value when the other paths leave.

Check the candidate boundaries before the planner ranks or rejects them.

A handler that continues still needs the old count unless the default moves
too.
"""


def f(package, count):
    count = 0
    count = _lines_12_15(count, package)
    save(count)


def _lines_12_15(count, package):
    try:  # split
        count = package.read().strip().lower()
    except KeyError:
        show('Missing number', package.name)  # split
    return count
