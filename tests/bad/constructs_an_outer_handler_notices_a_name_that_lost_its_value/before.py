"""An outer handler notices a name that lost its value.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

If `finish` fails, `error` has no value. The caller of a helper has one.
"""


def show(item, error):
    try:
        base = item.base  # split
        label = base.strip()
        try:
            emit(label)
        except OSError as problem:
            item.close()
        finish(label)  # split
    except ValueError:
        report(error)
    return item


def show_2(item, error):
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
    return item
