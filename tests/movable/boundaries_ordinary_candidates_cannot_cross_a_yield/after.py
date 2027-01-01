"""Ordinary candidates cannot cross a yield.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def stream(data):
    entry = _lines_8_8(data)
    yield entry


def _lines_8_8(data):
    entry = parse(data)  # split
    return entry
