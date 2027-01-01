"""Parallel accumulators finish together before the caller saves the result.

Related results must earn their shared boundary in the first plan.
"""


def bill(service, batch):
    caption, invoice = _lines_8_22(batch, service)
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message


# WS213
def _lines_8_22(batch, service):
    pending = [*batch.local, *(entry.item for entry in batch.foreign)]
    base, title = service.prepare(batch.main, pending)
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
    caption = render(title, labels)
    invoice = total(base, prices, charges)
    return (caption, invoice)
