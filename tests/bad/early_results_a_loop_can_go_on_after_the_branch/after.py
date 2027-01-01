"""A loop can go on after the branch.

Returning directly would skip the remaining orders.
"""


def find(orders, rates):
    for order in orders:
        if order.is_express:
            is_done, result = _lines_10_17(order, rates)
            if is_done:
                return result
    return None


# WS207
def _lines_10_17(order, rates):
    weight = order.weight
    limit = rates.find_limit(order.country)
    if weight > limit:
        if order.is_fragile:
            return True, None
        return True, rates.freight
    if order.is_paid:
        return True, rates.express
    return False, None
