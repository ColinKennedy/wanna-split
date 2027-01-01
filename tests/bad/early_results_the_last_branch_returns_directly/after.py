"""The last branch returns directly.

The function gives back None after it, so the caller needs no test.
"""


def describe(order, style):
    if order.is_open:
        return _lines_9_16(order, style)
    return None


# WS205
def _lines_9_16(order, style):
    name = order.customer.name
    total = order.count_total()
    if total > 100:
        return style.bold(name)
    if total > 0:
        return style.plain(name)
    log(name)
    log(total)
