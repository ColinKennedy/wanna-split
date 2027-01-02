"""A step takes at most three values.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.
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
    raw = item.code[start]
    clean = raw.strip(end)
    label = clean.replace(mark, '')
    return check(item, label)
