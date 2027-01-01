"""A few named calls already read as steps.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.
"""


def show(item):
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
    label = _lines_28_31(item)
    return check(item, label)


# WS202
def _lines_28_31(item):
    prepare()
    raw = load(item)
    clean = strip(raw)
    label = upper(clean)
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
    prepare()
    label = _lines_55_57(item)
    return check(item, label)


# WS201
def _lines_55_57(item):
    raw = item.code
    clean = strip(raw)
    label = upper(clean)
    return label
