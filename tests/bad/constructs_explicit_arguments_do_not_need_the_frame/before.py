"""Explicit arguments do not need the frame.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
bad/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: raw = item.code
# Was: yield label
# Now: raw = super(Child, item).code
def show(item):
    raw = super(Child, item).code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return check(label)


# Was: raw = item.code
# Was: yield label
# Now: raw = vars(item)['code']
def show_2(item):
    raw = vars(item)['code']  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return check(label)


# Was: raw = item.code
# Was: yield label
# Now: raw = dir(item)[0]
def show_3(item):
    raw = dir(item)[0]  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return check(label)
