"""A step ends with the final name of its result.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.

``Was`` compares with ``show`` in
bad/complete_a_step_starts_with_what_only_it_uses.
"""


# Was: prepare()
# Was: return check(item, label)
# Now: title = label[:9]
# Now: return check(item, title)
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
    title = _lines_35_38(item)
    return check(item, title)


# WS201
def _lines_35_38(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    title = label[:9]
    return title


# Was: prepare()
# Was: return check(item, label)
# Now: title = label
# Now: return check(item, title)
def show_2(item, start, end, mark):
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
    title = _lines_65_68(item)
    return check(item, title)


# WS201
def _lines_65_68(item):
    raw = item.code
    clean = raw.strip()
    label = clean.upper()
    title = label
    return title
