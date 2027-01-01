"""Computed inputs and unfinished outputs are reported.

Tell values that stay inside a range from names that the caller still needs.
"""


def total(order, rate):
    amount = order.amount
    fee = amount * rate
    fee = _lines_10_10(fee, order)
    return pay(amount, fee)


def _lines_10_10(fee, order):
    fee = fee + order.extra  # split
    return fee


def total_2(order, rate):
    amount = _lines_15_15(order)
    fee = amount * rate
    fee = fee + order.extra
    return pay(amount, fee)


def _lines_15_15(order):
    amount = order.amount  # split
    return amount
