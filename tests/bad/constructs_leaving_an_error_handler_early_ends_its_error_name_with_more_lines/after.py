"""Leaving an error handler early ends its error name.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(items, error):
    return _lines_10_17(error, items)


def _lines_10_17(error, items):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as error:
            log(error)
            continue
    return check(error)


def show_2(items, error):
    return _lines_21_28(error, items)


def _lines_21_28(error, items):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as error:
            log(error)
            break
    return check(error)
