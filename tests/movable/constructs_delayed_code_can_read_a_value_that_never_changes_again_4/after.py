"""Delayed code can read a value that never changes again.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


def show(item):
    label = _lines_13_15(item)
    class Later:
        text = label
    return Later()


def _lines_13_15(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
