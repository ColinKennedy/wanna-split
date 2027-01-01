"""A global can be read but not replaced elsewhere.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    global LIMIT
    base = LIMIT + item.base  # split
    limit = base * 2
    size = limit + 1  # split
    return check(size)
