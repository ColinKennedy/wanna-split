"""Leaving an error handler early ends its error name.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(items, error):
    _lines_10_16(items)
    return check(error)


def _lines_10_16(items):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as problem:
            log(problem)
            continue  # split


def show_2(items, error):
    _lines_21_27(items)
    return check(error)


def _lines_21_27(items):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as problem:
            log(problem)
            break  # split
