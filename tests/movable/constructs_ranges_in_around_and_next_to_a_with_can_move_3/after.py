"""Ranges in around and next to a with can move.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: yield label
# Was: return check(label)
# Now: with item.lock:
# Now: return check(label)
def show(item):
    label = _lines_17_19(item)
    with item.lock:
        return check(label)


def _lines_17_19(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
