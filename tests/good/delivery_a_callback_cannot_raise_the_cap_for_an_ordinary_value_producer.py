"""A callback cannot raise the cap for an ordinary value producer.

Check the boundary between preparing records and dispatching batches.
"""


def total(items, rate, discount, round_value):
    subtotal = sum(items)
    adjusted = subtotal * rate - discount
    cost = round_value(adjusted)
    return receipt(cost)
