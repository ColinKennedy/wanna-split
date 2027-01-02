"""A step needs an outcome.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.

Nothing reads the label.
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
    _lines_30_33(item)
    return check(item)


# WS208
def _lines_30_33(item):
    raw = item.code
    clean = raw.strip()
    if clean:
        emit(clean.upper())
