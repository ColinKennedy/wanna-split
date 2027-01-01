"""A value that a with may fail to replace is still needed.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The helper gives `total` back if that is the only value it can have.

Here `guard` can hide an error of `measure`. The first total then stays.
"""


def show(item, guard):
    total = _lines_14_16(item)
    with guard():
        limit = measure(item)
    return check(total)


def _lines_14_16(item):
    raw = item.code  # split
    clean = raw.strip()
    total = clean.size  # split
    return total
