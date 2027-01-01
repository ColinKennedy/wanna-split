"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: yield label
# Now: warnings.warn(label, stacklevel=2)
def show(item):
    label = _lines_17_19(item)
    warnings.warn(label, stacklevel=2)
    return check(label)


def _lines_17_19(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
