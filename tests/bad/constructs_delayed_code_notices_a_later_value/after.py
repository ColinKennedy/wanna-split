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
    fits = lambda size: size < limit and size in sizes  # split
    return fits


def show_2(item):
    fits = _lines_21_25(item)
    item.start(fits)
    other = item.limit
    return check(fits, other)


def _lines_21_25(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = (size < limit for size in sizes)  # split
    return fits


def show_3(item):
    fits = _lines_32_36(item)
    item.start(fits)
    other = item.limit
    return check(fits, other)


def _lines_32_36(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = chain(size < limit for size in sizes)  # split
    return fits


def show_4(item):
    fits = _lines_43_47(item)
    item.start(fits)
    other = item.limit
    return check(fits, other)


def _lines_43_47(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = any(size < limit for size in sizes)  # split
    return fits


def show_5(item):
    fits = _lines_54_58(item)
    item.start(fits)
    limit = item.limit
    return check(fits, limit)


def _lines_54_58(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = any(size < limit for size in sizes)  # split
    return fits


def show_6(item):
    fits = _lines_65_69(item)
    item.start(fits)
    other = item.limit
    return check(fits, other)


def _lines_65_69(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = sorted(sizes, key=lambda size: size < limit)  # split
    return fits


def show_7(item):
    fits = _lines_76_80(item)
    item.start(fits)
    limit = item.limit
    return check(fits, limit)


def _lines_76_80(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = sorted(sizes, key=lambda size: size < limit)  # split
    return fits
