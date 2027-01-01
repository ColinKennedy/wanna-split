"""Ranges in around and next to a with can move.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


def show(item, reader):
    text = _lines_13_15(item, reader)
    return check(text)


def _lines_13_15(item, reader):
    path = item.path  # split
    with reader(path) as source:
        text = source.read()  # split
    return text
