"""Ordinary candidates cannot cross a yield.

Check the candidate boundaries before the planner ranks or rejects them.

``Was`` compares with ``stream`` in
bad/boundaries_ordinary_candidates_cannot_cross_a_yield.
"""


def stream(data):
    entry = parse(data)  # split
    yield entry  # split


def stream_2(data):
    entry = parse(data)
    yield entry  # split


# Was: yield entry
# Now: yield from entry
def stream_3(data):
    entry = parse(data)  # split
    yield from entry  # split


# Was: yield entry
# Now: yield from entry
def stream_4(data):
    entry = parse(data)
    yield from entry  # split
