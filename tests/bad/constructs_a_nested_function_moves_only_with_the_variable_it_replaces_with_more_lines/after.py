"""A nested function moves only with the variable it replaces.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    return _lines_10_17(item)


def _lines_10_17(item):
    count = 0  # split
    def add(size):
        nonlocal count
        count += size
        return count
    sizes = item.sizes
    totals = [add(size) for size in sizes]
    return check(totals, count)
