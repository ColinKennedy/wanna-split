"""Enforce the input and keep unrelated operations visible.

The input lookup and a final conversion to a different coordinate system.

``Was`` compares with ``highlights`` in
bad/conversion_convert_the_success_and_empty_result_together_after_the_lookup.
"""


# Was: missing = span == (-1, -1)
# Now: missing = text == ''
def highlights(document):
    text = read(document)
    span = search(text)
    missing = text == ''
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: missing = span == (-1, -1)
# Now: missing = span == (sentinel(), -1)
def highlights_2(document):
    text = read(document)
    span = search(text)
    missing = span == (sentinel(), -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: if missing:
# Now: if check(missing):
def highlights_3(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if check(missing):
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: return []
# Now: return fallback()
def highlights_4(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return fallback()
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: return []
# Now: return [DEFAULT]
def highlights_5(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return [DEFAULT]
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: [0, span[0] + 1, 0],
# Now: [0, span[position()] + 1, 0],
def highlights_6(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[position()] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: [0, span[0] + 1, 0],
# Now: [0, adapt(span[0]) + 1, 0],
def highlights_7(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, adapt(span[0]) + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: [1, span[1] + 1, 0],
# Now: [1, span[1] + offset(), 0],
def highlights_8(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + offset(), 0],
    ]


# Was: [1, span[1] + 1, 0],
# Now: [1, OTHER[1] + 1, 0],
def highlights_9(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, OTHER[1] + 1, 0],
    ]


# Was: span = search(text)
# Now: span = text
def highlights_10(document):
    text = read(document)
    span = text
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]


# Was: text = read(document)
# Now: missing = unavailable(document)
# Now: text = read(document, missing)
def highlights_11(document):
    missing = unavailable(document)
    text = read(document, missing)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return []
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]
