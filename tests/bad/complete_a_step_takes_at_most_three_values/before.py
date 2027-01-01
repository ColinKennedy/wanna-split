"""A step takes at most three values.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.

``Was`` compares with ``show`` in
bad/complete_a_step_starts_with_what_only_it_uses.
"""


# Was: raw = item.code
# Was: clean = raw.strip()
# Now: raw = item.code[start]
# Now: clean = raw.strip(end)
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
    label = clean.upper()
    return check(item, label)
