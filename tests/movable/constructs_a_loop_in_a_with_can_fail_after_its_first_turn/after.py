"""A loop in a with can fail after its first turn.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, guard):
    total = 0
    with guard():
        _lines_12_15(item)
    return check(total)


def _lines_12_15(item):
    base = item.base  # split
    limit = base * 2
    for size in item.sizes:
        emit(min(limit, size))  # split
