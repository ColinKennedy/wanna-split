"""Names of a nested function are not names of its parent.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The parameter `raw` and the local `clean` only look like ours.

This one is ours, so the caller needs it back.
"""


def show(item):
    label = _lines_14_16(item)
    def later(raw):
        clean = raw.name
        return clean
    return later(label), lambda raw: raw


def _lines_14_16(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
