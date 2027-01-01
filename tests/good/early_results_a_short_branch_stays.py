"""A short branch stays.

The test after the call would take as much room as the branch does.
"""


def choose(order, rates):
    if order.is_express:
        weight = order.weight
        limit = rates.limit
        if weight > limit:
            return None
        if order.is_paid:
            return rates.express
    log(order)
    return rates.standard
