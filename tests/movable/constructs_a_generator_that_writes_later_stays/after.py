"""A generator that writes later stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    sizes = _lines_10_12(item)
    item.start(sizes)
    return check(sizes, last)


def _lines_10_12(item):
    base = item.base  # split
    limit = base * 2
    sizes = (size for size in item.sizes if size < limit)  # split
    return sizes
