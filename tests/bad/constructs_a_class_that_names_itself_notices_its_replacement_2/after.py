"""A class that names itself notices its replacement.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    Size = _lines_10_16(item)
    return Size


def _lines_10_16(item):
    base = item.base  # split
    limit = base * 2
    class Size:
        top = limit
        def grow(self):
            return Size()
    Size = register(Size)  # split
    return Size
