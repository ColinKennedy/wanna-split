"""A single projection or a plain return does not need a converter.

The input lookup and a final conversion to a different coordinate system.
"""


def highlights(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return span


def highlights_2(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [span[0] + 1, span[1] + 1]


def highlights_3(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1]]


def highlights_4(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0]], [1, span[1]]]


def highlights_5(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1], [1, span[0] + 1]]


def highlights_6(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1], [1, span[1] + 0]]


def highlights_7(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1], [1, text[1] + 1]]


def highlights_8(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [[0, span[0] + 1], [1, span[1] + 1, tick()]]
