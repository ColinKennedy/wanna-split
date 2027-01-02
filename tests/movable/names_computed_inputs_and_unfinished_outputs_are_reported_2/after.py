"""Computed inputs and unfinished outputs are reported.

Tell values that stay inside a range from names that the caller still needs.
"""


def total(order, rate):
    amount = _lines_8_8(order)
    fee = amount * rate
    fee = fee + order.extra
    return pay(amount, fee)


def _lines_8_8(order):
    amount = order.amount  # split
    return amount
