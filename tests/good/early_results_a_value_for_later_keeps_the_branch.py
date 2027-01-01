"""A value for later keeps the branch.

The helper cannot return early and also hand over the weight.
"""


def choose(order, rates):
    weight = 0
    if order.is_express:
        weight = order.weight
        limit = rates.find_limit(order.country)
        name = order.name
        if weight > limit:
            if name:
                return None
            return rates.freight
        if order.is_paid:
            return rates.express
    return rates.price(weight)
