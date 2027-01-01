"""A helper cannot see the variables around a nested function.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def outer(prefix):

    def _lines_11_13(item):
        raw = item.code
        clean = PREFIX + raw
        label = clean.upper()
        return label

    def show(item):
        label = _lines_11_13(item)
        return check(label)
    return show
