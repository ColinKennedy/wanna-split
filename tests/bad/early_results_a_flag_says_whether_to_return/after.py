"""A flag says whether to return.

The branch can return None, so None cannot also mean "carry on".
"""


def choose(order, rates):
    if order.is_express:
        is_done, result = _lines_9_16(order, rates)
        if is_done:
            return result
    log(order)
    return rates.standard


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
