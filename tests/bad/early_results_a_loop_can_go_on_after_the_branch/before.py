"""A loop can go on after the branch.

Returning directly would skip the remaining orders.
"""


def find(orders, rates):
    for order in orders:
        if order.is_express:
            weight = order.weight
            limit = rates.find_limit(order.country)
            if weight > limit:
                if order.is_fragile:
                    return None
                return rates.freight
            if order.is_paid:
                return rates.express
    return None
