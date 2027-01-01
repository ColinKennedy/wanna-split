"""List expansion does not exempt stored generators or hidden reads.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``bill`` in
bad/related_results_parallel_accumulators_finish_together_before_the_caller_saves_the_result.
"""


# Was: caption = render(title, labels)
# Now: caption = render(batch.caption)
def bill(service, batch):
    pending = [*batch.local, *(entry.item for entry in batch.foreign)]
    message, price = _lines_14_30(batch, pending, service)
    return price, message


# WS213
def _lines_15_25(batch, pending, service):
    labels = []
    prices = []
    charges = []
    for index, row in enumerate(batch.local):
        price, note = service.prepare(row, pending[index + 1:])
        labels.append(note)
        prices.append(price)
    for index, entry in enumerate(batch.foreign, start=len(batch.local)):
        price, note = service.prepare(entry.item, pending[index + 1:])
        charges.append(price)
        labels.append(note)
    return (charges, prices)


# WS213
def _lines_14_30(batch, pending, service):
    base, title = service.prepare(batch.main, pending)
    charges, prices = _lines_15_25(batch, pending, service)
    caption = render(batch.caption)
    invoice = total(base, prices, charges)
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return (message, price)
