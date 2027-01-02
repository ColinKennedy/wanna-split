"""Enforce the input and keep unrelated operations visible.

The input lookup and a final conversion to a different coordinate system.

``Was`` compares with ``highlights`` in
bad/conversion_convert_the_success_and_empty_result_together_after_the_lookup.
"""


# Was: return []
# Now: return fallback()
def highlights(document):
    text = read(document)
    span = search(text)
    missing = span == (-1, -1)
    if missing:
        return fallback()
    return [
        [0, span[0] + 1, 0],
        [1, span[1] + 1, 0],
    ]
