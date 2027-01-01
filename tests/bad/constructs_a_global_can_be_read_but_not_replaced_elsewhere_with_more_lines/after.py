"""A global can be read but not replaced elsewhere.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    global LIMIT
    base = LIMIT + item.base
    limit = base * 2
    LIMIT = limit + 1  # split
    return check(LIMIT)


def outer(item):
    return _lines_18_26()


def _lines_18_26():
    limit = 0
    def show(size):
        nonlocal limit
        base = limit + size  # split
        total = base * 2
        best = total + 1
        limit = best
        return check(best)
    return show, limit
