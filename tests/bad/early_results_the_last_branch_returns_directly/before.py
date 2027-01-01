"""The last branch returns directly.

The function gives back None after it, so the caller needs no test.
"""


def describe(order, style):
    if order.is_open:
        name = order.customer.name
        total = order.count_total()
        if total > 100:
            return style.bold(name)
        if total > 0:
            return style.plain(name)
        log(name)
        log(total)
    return None
