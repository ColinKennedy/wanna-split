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
    label = _lines_16_18(item)
    return lambda: label


def _lines_16_18(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


# Was: yield label
# Was: return check(label)
# Now: return (label for _ in item.sizes)
def show_2(item):
    label = _lines_26_28(item)
    return (label for _ in item.sizes)


def _lines_26_28(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


def show_3(item):
    label = _lines_33_35(item)
    def later():
        return label
    return later


def _lines_33_35(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label


def show_4(item):
    label = _lines_42_44(item)
    class Later:
        text = label
    return Later()


def _lines_42_44(item):
    raw = item.code  # split
    clean = raw.strip()
    label = clean.upper()  # split
    return label
