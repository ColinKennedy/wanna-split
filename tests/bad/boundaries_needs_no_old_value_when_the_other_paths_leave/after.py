"""Needs no old value when the other paths leave.

Check the candidate boundaries before the planner ranks or rejects them.

A handler that continues still needs the old count unless the default moves
too.
"""


def f(package, count):
    count = 0
    count = _lines_12_15(package)
    save(count)


def _lines_12_15(package):
    try:  # split
        count = package.read().strip().lower()
    except KeyError:
        raise LookupError('Missing number', package.name)  # split
    return count


def f_2(package, count):
    count = 0
    count = _lines_21_24(count, package)
    save(count)


def _lines_21_24(count, package):
    try:  # split
        count = package.read().strip().lower()
    except KeyError:
        show('Missing number', package.name)  # split
    return count


def f_3(package, count):
    count = _lines_29_33(package)
    save(count)


def _lines_29_33(package):
    count = 0  # split
    try:
        count = package.read().strip().lower()
    except KeyError:
        show('Missing number', package.name)  # split
    return count
