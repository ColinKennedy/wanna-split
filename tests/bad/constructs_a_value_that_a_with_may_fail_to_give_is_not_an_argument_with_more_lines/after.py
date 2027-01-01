"""A value that a with may fail to give is not an argument.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

`guard` can hide an error, so `raw` may have no value after it. That is only a
problem if the limit is high. An argument is always read.
"""


def show(item, guard):
    item.start()
    _lines_14_19(guard, item)
    return check(item)


def _lines_14_19(guard, item):
    with guard():
        raw = item.code
    base = item.base
    limit = base * 2
    if limit > 3:
        emit(raw)  # split
