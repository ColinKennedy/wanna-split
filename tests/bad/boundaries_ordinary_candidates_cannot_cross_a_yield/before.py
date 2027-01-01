"""Ordinary candidates cannot cross a yield.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def stream(data):
    entry = parse(data)  # split
    yield entry


# Was: yield entry
# Now: yield from entry
def stream_2(data):
    entry = parse(data)  # split
    yield from entry
