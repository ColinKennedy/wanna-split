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


# Was: return result or default()
# Now: return {'values': result, 'allowed': sorted(allowed)}
def normalize_2(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_24_29(values)
    return {'values': result, 'allowed': sorted(allowed)}


# WS201
def _lines_24_29(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result


# Was: return result or default()
# Now: return result['price'] * result['quantity']
def normalize_3(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_38_43(values)
    return result['price'] * result['quantity']


# WS201
def _lines_38_43(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result


# Was: return result or default()
# Now: return separator.join(result)
def normalize_4(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_52_57(values)
    return separator.join(result)


# WS201
def _lines_52_57(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result


# Was: return result or default()
# Now: return (result, allowed)
def normalize_5(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_66_71(values)
    return (result, allowed)


# WS201
def _lines_66_71(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result
