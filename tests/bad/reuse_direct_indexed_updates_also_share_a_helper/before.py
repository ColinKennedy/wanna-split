"""Direct indexed updates also share a helper.

The same terminal computation can be named once and called in two places.
"""


def apply(first, second, factor):
    for item in first.values():
        item['cost'] = item['cost'] * factor
    flush(first)
    for item in second.values():
        item['cost'] = item['cost'] * factor
    flush(second)
