"""A loop in a with can fail after its first turn.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, guard):
    total = 0
    total = _lines_11_15(guard, item, total)
    return check(total)


def _lines_11_15(guard, item, total):
    with guard():
        base = item.base
        limit = base * 2
        for size in item.sizes:  # split
            total = min(limit, size)
    return total
