"""A try that is a whole branch has to hide more than one name.

Check which ranges are complete enough to compete on their evidence.  Each test
changes one line of a complete step, so only one rule can be the reason that it
no longer counts. Both versions can move safely.
"""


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
    prepare()
    prepare()
    if source.is_ready:
        try:
            key = source.key()
        except LookupError:
            size = source.fallback
        else:
            size = lookup(key).size
    return check(size)
