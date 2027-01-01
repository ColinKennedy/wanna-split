"""A guarded computation can build a mapping without a receiver or rebinding.

Building the final result can be a complete step after a fallible lookup.
"""


def invoice(code):
    product = _lines_8_10(code)
    return _lines_11_17(product)


# WS202
def _lines_8_10(code):
    product = lookup(code)
    if product is None:
        raise UnknownProduct(code)
    return product


# WS205
def _lines_11_17(product):
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row
