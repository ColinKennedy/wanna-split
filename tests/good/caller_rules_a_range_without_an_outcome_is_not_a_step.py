"""A range without an outcome is not a step.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

Nothing reads the average.

``Was`` compares with ``review`` in
bad/caller_rules_a_range_without_an_outcome_is_not_a_step.
"""


# Was: return check(item, limit, average)
# Now: return check(item, limit)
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
    parts = item.parts
    total = 0
    for part in parts:
        total += part.size
    average = total / len(parts)
    item.close()
    return check(item, limit)
