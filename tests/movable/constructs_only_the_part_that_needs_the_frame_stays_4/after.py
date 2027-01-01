"""Only the part that needs the frame stays.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

The same line in the middle of the steps keeps them apart.

``Was`` compares with ``show`` in
movable/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: def show(item):
# Was: yield label
# Now: async def show(item):
# Now: async for part in label: send(part)
async def show_4(item):
    label = _lines_19_21(item)
    async for part in label: send(part)
    return check(label)


def _lines_19_21(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
