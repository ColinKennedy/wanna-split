"""A decision record or calculation in the return can justify a helper.

A useful helper leaves another meaningful step in its caller.
"""


def normalize(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_10_15(values)
    return result or default()


# WS201
def _lines_10_15(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result
