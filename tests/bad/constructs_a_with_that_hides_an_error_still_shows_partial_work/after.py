"""A with that hides an error still shows partial work.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

Every error comes before the only new value.

An error in the last line leaves the new total behind.

The old total is still there if the body fails.
"""


def show(item, guard):
    total = 0
    with guard():
        total = _lines_18_20(item)
        item.done = True
        emit(total)
    return check(total)


def _lines_18_20(item):
    base = item.base  # split
    limit = base * 2
    total = min(limit, 9)  # split
    return total


def show_2(item, guard):
    item.start()
    total = _lines_28_31(guard, item)
    return check(total)


def _lines_28_31(guard, item):
    base = item.base  # split
    limit = base * 2
    with guard():
        total = min(limit, item.size)  # split
    return total
