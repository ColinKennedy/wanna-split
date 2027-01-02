"""A plain final store can return a replacement without parameter credit.

Identify validation that belongs to a computed result, even without a private
local.
"""


def render(bounds):
    low, high = bounds
    bounds = (max(0, low), min(100, high))
    return display(bounds)
