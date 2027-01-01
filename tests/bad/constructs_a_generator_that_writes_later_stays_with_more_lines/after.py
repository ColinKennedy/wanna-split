"""A generator that writes later stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    base = item.base
    limit = base * 2
    return _lines_12_14(item, limit)


def _lines_12_14(item, limit):
    sizes = ((last := size) for size in item.sizes if size < limit)  # split
    item.start(sizes)
    return check(sizes, last)
