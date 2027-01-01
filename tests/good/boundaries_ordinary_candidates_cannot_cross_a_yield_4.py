"""Ordinary candidates cannot cross a yield.

Check the candidate boundaries before the planner ranks or rejects them.

``Was`` compares with ``stream`` in
movable/boundaries_ordinary_candidates_cannot_cross_a_yield.
"""


def stream(data):
    entry = parse(data)
    yield entry  # split
