"""A guarded computation can build a mapping without a receiver or rebinding.

Building the final result can be a complete step after a fallible lookup.
"""


def invoice(code):
    product = lookup(code)
    if product is None:
        raise UnknownProduct(code)
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row
