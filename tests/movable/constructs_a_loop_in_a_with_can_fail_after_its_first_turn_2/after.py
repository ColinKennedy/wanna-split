"""A loop in a with can fail after its first turn.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, guard):
    total = _lines_10_15(guard, item)
    return check(total)


def _lines_10_15(guard, item):
    total = 0  # split
    with guard():
        base = item.base
        limit = base * 2
        for size in item.sizes:
            total = min(limit, size)  # split
    return total
