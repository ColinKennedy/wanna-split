"""Computed inputs and unfinished outputs are reported.

Tell values that stay inside a range from names that the caller still needs.
"""


def total(order, rate):
    amount = order.amount
    fee = amount * rate
    fee = fee + order.extra  # split
    return pay(amount, fee)


def total_2(order, rate):
    amount = order.amount  # split
    fee = amount * rate
    fee = fee + order.extra
    return pay(amount, fee)
