"""An entry guard or an unrelated decision does not make a calling workflow.

Building the final result can be a complete step after a fallible lookup.

``Was`` compares with ``invoice`` in
bad/terminal_a_guarded_computation_can_build_a_mapping_without_a_receiver_or_rebinding.
"""


# Was: def invoice(code):
# Was: product = lookup(code)
# Now: def invoice(product):
def invoice(product):
    if product is None:
        raise UnknownProduct(code)
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row


# Was: product = lookup(code)
# Now: product = code.product
def invoice_2(code):
    product = code.product
    if product is None:
        raise UnknownProduct(code)
    amount = product.quantity * product.price
    row = {'amount': amount}
    if product.tax:
        row['tax'] = amount * product.tax
    if product.discount:
        row['discount'] = amount * product.discount
    return row
