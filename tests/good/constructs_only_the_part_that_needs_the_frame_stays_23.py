"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: yield label
# Now: send(sys._getframe(1), raw)
# Now: send(sys._getframe(1), label)
def show(item):
    raw = item.code
    send(sys._getframe(1), raw)  # split
    clean = raw.strip()
    label = clean.upper()
    send(sys._getframe(1), label)
    return check(label)
