"""A helper cannot see the variables around a nested function.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def outer(prefix):
    def show(item):
        raw = item.code  # split
        clean = PREFIX + raw
        label = clean.upper()  # split
        return check(label)
    return show
