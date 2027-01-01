"""A with that hides an error still shows partial work.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

Every error comes before the only new value.

An error in the last line leaves the new total behind.

The old total is still there if the body fails.
"""


def show(item, guard):
    item.start()
    total = _lines_17_20(guard, item)
    return check(total)


def _lines_17_20(guard, item):
    base = item.base  # split
    limit = base * 2
    with guard():
        total = min(limit, item.size)  # split
    return total
