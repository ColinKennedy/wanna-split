"""An entry guard or an unrelated decision does not make a calling workflow.

Building the final result can be a complete step after a fallible lookup.

``Was`` compares with ``invoice`` in
bad/terminal_a_guarded_computation_can_build_a_mapping_without_a_receiver_or_rebinding.
"""


# Was: if product is None:
# Now: if code is None:
def invoice(code):
    product = lookup(code)
    if code is None:
        raise UnknownProduct(code)
    row = _lines_16_21(product)
    return row


# WS201
def _lines_16_21(product):
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row


# Was: if product is None:
# Was: raise UnknownProduct(code)
def invoice_2(code):
    product = lookup(code)
    row = _lines_29_34(product)
    return row


# WS201
def _lines_29_34(product):
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row
