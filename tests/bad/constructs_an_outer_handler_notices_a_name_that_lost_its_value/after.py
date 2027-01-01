"""An outer handler notices a name that lost its value.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

If `finish` fails, `error` has no value. The caller of a helper has one.
"""


def show(item, error):
    try:
        _lines_13_19(item)
    except ValueError:
        report(error)
    return item


def _lines_13_19(item):
    base = item.base  # split
    label = base.strip()
    try:
        emit(label)
    except OSError as problem:
        item.close()
    finish(label)  # split


def show_2(item, error):
    _lines_26_35(error, item)
    return item


def _lines_26_35(error, item):
    try:  # split
        base = item.base
        label = base.strip()
        try:
            emit(label)
        except OSError as error:
            item.close()
        finish(label)
    except ValueError:
        report(error)  # split
