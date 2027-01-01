"""A new value stays with the closure that reads it.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


def show(item, emit):
    label = item.name
    label = _lines_11_14(emit, item, label)
    return emit(label)


def _lines_11_14(emit, item, label):
    emit(lambda: label)
    raw = item.code
    clean = raw.strip()
    label = clean.upper()  # split
    return label
