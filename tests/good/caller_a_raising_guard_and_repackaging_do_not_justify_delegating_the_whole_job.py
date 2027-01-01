"""A raising guard and repackaging do not justify delegating the whole job.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``normalize`` in
bad/caller_a_decision_record_or_calculation_in_the_return_can_justify_a_helper.
"""


# Was: return result or default()
# Now: return result
def normalize(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result


# Was: return result or default()
# Now: return dict(result)
def normalize_2(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return dict(result)


# Was: return result or default()
# Now: return list(result)
def normalize_3(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return list(result)


# Was: return result or default()
# Now: return tuple(result)
def normalize_4(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return tuple(result)


# Was: return result or default()
# Now: return set(result)
def normalize_5(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return set(result)
