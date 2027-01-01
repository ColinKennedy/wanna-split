"""A function that calls itself notices its replacement.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

Every inner call goes through the cache, unless a helper made `count`.
"""


def show(item):
    count = _lines_12_15(item)
    item.close()
    return count(item.size)


def _lines_12_15(item):
    base = item.base  # split
    limit = base * 2
    def count(size):
        return 1 if size > limit else count(size + 1)  # split
    return count
