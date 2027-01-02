"""Direct indexed updates also share a helper.

The same terminal computation can be named once and called in two places.
"""


def apply(first, second, factor):
    _lines_8_10(first, factor)
    _lines_11_13(second, factor)


# WS210, changes first
def _lines_8_10(first, factor):
    for item in first.values():
        item['cost'] = item['cost'] * factor
    flush(first)


# WS210, changes second
def _lines_11_13(second, factor):
    for item in second.values():
        item['cost'] = item['cost'] * factor
    flush(second)
