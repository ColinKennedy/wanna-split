"""Delayed code can read a value that never changes again.

Judge each range by itself around `with`, closures, generators and frames.
Most tests pair a range that can move with a sibling that cannot. The two
differ only in what makes the move unsafe.

``Was`` compares with ``show`` in
bad/constructs_only_the_part_that_needs_the_frame_stays.
"""


# Was: yield label
# Was: return check(label)
# Now: return lambda: label
def show(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return lambda: label


# Was: yield label
# Was: return check(label)
# Now: return (label for _ in item.sizes)
def show_2(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return (label for _ in item.sizes)


def show_3(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    def later():
        return label
    return later


def show_4(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    class Later:
        text = label
    return Later()
