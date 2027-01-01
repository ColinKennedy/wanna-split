"""A new value stays with the closure that reads it.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, emit):
    title = item.name
    emit(lambda: title)
    label = _lines_12_14(item)
    return emit(label)


def _lines_12_14(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
