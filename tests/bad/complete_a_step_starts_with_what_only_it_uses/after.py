"""A step starts with what only it uses.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.

`raw` is of no use to the caller.
"""


def show(item, start, end, mark):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    label = _lines_31_33(item)
    return check(item, label)


# WS201
def _lines_31_33(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    return label


def show_2(item):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    label = _lines_56_59(item)
    return check(item, label)


# WS201
def _lines_56_59(item):
    raw = item.code
    clean = raw.strip()
    first = clean.upper()
    label = first.title()
    return label
