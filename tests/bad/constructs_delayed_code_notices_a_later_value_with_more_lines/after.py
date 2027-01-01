"""Delayed code notices a later value.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    base = item.base
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits, limit = _lines_14_16(item, limit, sizes)
    return check(fits, limit)


def _lines_14_16(item, limit, sizes):
    fits = lambda size: size < limit and size in sizes  # split
    item.start(fits)
    limit = item.limit
    return (fits, limit)


def show_2(item):
    base = item.base
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits, limit = _lines_25_27(item, limit, sizes)
    return check(fits, limit)


def _lines_25_27(item, limit, sizes):
    fits = (size < limit for size in sizes)  # split
    item.start(fits)
    limit = item.limit
    return (fits, limit)


def show_3(item):
    base = item.base
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits, limit = _lines_36_38(item, limit, sizes)
    return check(fits, limit)


def _lines_36_38(item, limit, sizes):
    fits = chain(size < limit for size in sizes)  # split
    item.start(fits)
    limit = item.limit
    return (fits, limit)
