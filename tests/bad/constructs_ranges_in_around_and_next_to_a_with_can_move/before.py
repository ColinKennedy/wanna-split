"""Ranges in around and next to a with can move.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
bad/constructs_only_the_part_that_needs_the_frame_stays.
"""


def show(item, lock):
    with lock:
        raw = item.code  # split
        clean = raw.strip()
        label = clean.upper()  # split
        return check(label)


def show_2(item, reader):
    path = item.path  # split
    with reader(path) as source:
        text = source.read()  # split
    return check(text)


# Was: yield label
# Was: return check(label)
# Now: with item.lock:
# Now: return check(label)
def show_3(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    with item.lock:
        return check(label)
