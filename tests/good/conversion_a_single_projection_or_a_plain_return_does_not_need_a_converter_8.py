"""A single projection or a plain return does not need a converter.

The input lookup and a final conversion to a different coordinate system.
"""


def highlights(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1], [1, span[1] + 1, tick()]]
