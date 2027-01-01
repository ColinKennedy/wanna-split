"""Delayed code notices a later value.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    fits = _lines_10_14(item)
    item.start(fits)
    other = item.limit
    return check(fits, other)


def _lines_10_14(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = sorted(sizes, key=lambda size: size < limit)  # split
    return fits
