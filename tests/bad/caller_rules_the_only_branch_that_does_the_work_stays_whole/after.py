"""The only branch that does the work stays whole.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

More calls at the start would be other work, so leave the source alone.
"""


def describe(order):
    if order.items:
        return _lines_13_27(order)
    order.close()
    return Summary(
        total=0,
        tax=0,
        average=0,
    )


# WS205
def _lines_13_27(order):
    prices = [item.price for item in order.items]
    total = sum(prices)
    average = total / len(prices)
    if average > order.limit:
        order.flag(average)
    discount = order.discount
    if discount:
        total = total - discount
    tax = total * order.rate
    if tax < order.least_tax:
        tax = order.least_tax
    shipping = order.shipping
    if total > order.free_shipping:
        shipping = 0
    return Summary(total + shipping, tax, average)
