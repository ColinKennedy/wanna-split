"""New names do not replace others.

The function already has a result and an is_done.
"""


def choose(order, rates, result, is_done):
    if order.is_express:
        weight = order.weight
        limit = rates.find_limit(order.country)
        if weight > limit:
            if order.is_fragile:
                return None
            return rates.freight
        if order.is_paid:
            return rates.express
    log(order, is_done)
    return result
