"""Convert the success and empty result together after the lookup.

The input lookup and a final conversion to a different coordinate system.
"""


def highlights(document):
    text = read(document)
    span = search(text)
    return _lines_10_16(span)


# WS205
def _lines_10_16(span):
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]
