"""A helper cannot delete for its caller.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, cache):
    raw = item.code
    clean = cache.find(raw)
    del cache  # split
    label = clean.upper()
    return check(label)
