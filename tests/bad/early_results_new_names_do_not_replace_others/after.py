"""New names do not replace others.

The function already has a result and an is_done.
"""


def choose(order, rates, result, is_done):
    if order.is_express:
        is_done_2, result_2 = _lines_9_16(order, rates)
        if is_done_2:
            return result_2
    log(order, is_done)
    return result


# WS207
def _lines_9_16(order, rates):
    weight = order.weight
    limit = rates.find_limit(order.country)
    if weight > limit:
        if order.is_fragile:
            return True, None
        return True, rates.freight
    if order.is_paid:
        return True, rates.express
    return False, None
