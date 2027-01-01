"""Plain statements with only effects are not a step.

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
    _lines_27_31(item)
    return check(item)


# WS209
def _lines_27_31(item):
    raw = item.code
    clean = raw.strip()
    item.name = clean.upper()
    if clean:
        item.size = len(clean)
