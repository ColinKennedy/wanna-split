"""Ranges in around and next to a with can move.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


def show(item, lock):
    with lock:
        label = _lines_14_16(item)
        return check(label)


def _lines_14_16(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
