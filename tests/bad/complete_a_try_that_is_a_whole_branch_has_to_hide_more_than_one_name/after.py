"""A try that is a whole branch has to hide more than one name.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.

``Was`` compares with ``measure`` in
good/complete_a_try_that_is_a_whole_branch_has_to_hide_more_than_one_name_2.py.
"""


# Was: prepare()
# Was: prepare()
# Now: part = key.part
# Now: key = part.key
def measure(source, size):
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
    if source.is_ready:
        size = _lines_31_38(source)
    return check(size)


# WS201
def _lines_31_38(source):
    try:
        key = source.key()
        part = key.part
        key = part.key
    except LookupError:
        size = source.fallback
    else:
        size = lookup(key).size
    return size
