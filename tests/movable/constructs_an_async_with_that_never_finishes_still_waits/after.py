"""An async with that never finishes still waits.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


async def show(item):
    label = _lines_10_12(item)
    if item.closed:
        async with item.lock:
            raise ValueError(label)
    return check(label)


def _lines_10_12(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
