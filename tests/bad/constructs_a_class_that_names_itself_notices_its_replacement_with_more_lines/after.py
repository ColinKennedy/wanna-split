"""A class that names itself notices its replacement.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item):
    base = item.base
    limit = base * 2
    Size = _lines_12_16(limit)
    return Size


def _lines_12_16(limit):
    class Size:  # split
        top = limit
        def grow(self):
            return Size()
    Size = register(Size)
    return Size
