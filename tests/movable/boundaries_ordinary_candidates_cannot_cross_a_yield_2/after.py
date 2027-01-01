"""Ordinary candidates cannot cross a yield.

Check the candidate boundaries before the planner ranks or rejects them.

``Was`` compares with ``stream`` in
movable/boundaries_ordinary_candidates_cannot_cross_a_yield.
"""


# Was: yield entry
# Now: yield from entry
def stream(data):
    entry = _lines_13_13(data)
    yield from entry


def _lines_13_13(data):
    entry = parse(data)  # split
    return entry
