"""Delayed code notices a later value.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = lambda size: size < limit and size in sizes  # split
    item.start(fits)
    other = item.limit
    return check(fits, other)


def show_2(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = (size < limit for size in sizes)  # split
    item.start(fits)
    other = item.limit
    return check(fits, other)


def show_3(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = chain(size < limit for size in sizes)  # split
    item.start(fits)
    other = item.limit
    return check(fits, other)


def show_4(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = any(size < limit for size in sizes)  # split
    item.start(fits)
    other = item.limit
    return check(fits, other)


def show_5(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = any(size < limit for size in sizes)  # split
    item.start(fits)
    limit = item.limit
    return check(fits, limit)


def show_6(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = sorted(sizes, key=lambda size: size < limit)  # split
    item.start(fits)
    other = item.limit
    return check(fits, other)


def show_7(item):
    base = item.base  # split
    scale = base + 1
    limit = scale * 2
    sizes = item.sizes
    fits = sorted(sizes, key=lambda size: size < limit)  # split
    item.start(fits)
    limit = item.limit
    return check(fits, limit)
