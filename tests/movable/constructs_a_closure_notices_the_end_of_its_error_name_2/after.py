"""A closure notices the end of its error name.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

`error` has no value when `check` runs. A helper would keep one alive.
"""


def show(item):
    check = None
    return _lines_13_20(check, item)


def _lines_13_20(check, item):
    try:  # split
        item.run()
    except OSError as error:
        base = item.base
        limit = base * 2
        check = lambda: fix(error, limit)
        item.start(check)
    return check  # split
