"""Leaving an error handler early ends its error name.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(items, error):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as problem:
            log(problem)
            continue  # split
    return check(error)


def show_2(items, error):
    for item in items:  # split
        base = item.base
        try:
            emit(base)
        except OSError as problem:
            log(problem)
            break  # split
    return check(error)
