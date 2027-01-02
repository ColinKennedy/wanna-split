"""An async with that never finishes still waits.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.
"""


async def show(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    if item.closed:
        async with item.lock:  # split
            raise ValueError(label)
    return check(label)
