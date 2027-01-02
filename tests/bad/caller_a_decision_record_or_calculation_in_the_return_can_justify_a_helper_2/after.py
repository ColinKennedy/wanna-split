"""A decision record or calculation in the return can justify a helper.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``normalize`` in
bad/caller_a_decision_record_or_calculation_in_the_return_can_justify_a_helper.
"""


# Was: return result or default()
# Now: return {'values': result, 'allowed': sorted(allowed)}
def normalize(values, allowed):
    if not isinstance(values, dict) or set(values) - allowed:
        raise ValueError(allowed)
    result = _lines_15_20(values)
    return {'values': result, 'allowed': sorted(allowed)}


# WS201
def _lines_15_20(values):
    result: dict = {}
    for key, number in values.items():
        whole = key in INTEGERS
        if whole and number != int(number):
            raise ValueError(key)
        result[key] = int(number) if whole else float(number)
    return result
