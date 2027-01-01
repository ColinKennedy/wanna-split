"""A range without an outcome is not a step.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

Nothing reads the average.
"""


def review(item, limit):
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
    average = _lines_28_32(item)
    item.close()
    return check(item, limit, average)


# WS201
def _lines_28_32(item):
    parts = item.parts
    total = 0
    for part in parts:
        total += part.size
    average = total / len(parts)
    return average
