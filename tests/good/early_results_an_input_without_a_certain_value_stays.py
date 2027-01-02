"""An input without a certain value stays.

Passing the limit would fail for an order that is not tracked, even if it is not heavy.
"""


def choose(order, rates):
    if order.is_tracked:
        limit = rates.limit
    if order.is_express:
        weight = order.weight
        country = order.country
        if weight > 100:
            if weight > limit:
                return None
            return rates.freight
        if country.is_near:
            return rates.express
    log(order)
    return rates.standard
