"""A flag says whether to return.

The branch can return None, so None cannot also mean "carry on".
"""


def choose(order, rates):
    if order.is_express:
        weight = order.weight
        limit = rates.find_limit(order.country)
        if weight > limit:
            if order.is_fragile:
                return None
            return rates.freight
        if order.is_paid:
            return rates.express
    log(order)
    return rates.standard
