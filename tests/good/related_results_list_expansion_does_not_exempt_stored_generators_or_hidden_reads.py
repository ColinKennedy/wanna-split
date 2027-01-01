"""List expansion does not exempt stored generators or hidden reads.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``bill`` in
bad/related_results_parallel_accumulators_finish_together_before_the_caller_saves_the_result.
"""


# Was: pending = [*batch.local, *(entry.item for entry in batch.foreign)]
# Now: pending = [*batch.local, (entry.item for entry in batch.foreign)]
def bill(service, batch):
    pending = [*batch.local, (entry.item for entry in batch.foreign)]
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
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message


# Was: pending = [*batch.local, *(entry.item for entry in batch.foreign)]
# Now: pending = [*batch.local, *(entry.item + batch.extra for entry in batch.foreign)]
def bill_2(service, batch):
    pending = [*batch.local, *(entry.item + batch.extra for entry in batch.foreign)]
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
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message


# Was: pending = [*batch.local, *(entry.item for entry in batch.foreign)]
# Now: pending = [*batch.local, *((price := entry.item) for entry in batch.foreign)]
def bill_3(service, batch):
    pending = [*batch.local, *((price := entry.item) for entry in batch.foreign)]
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
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message


def bill_4(service, batch):
    pending = [*batch.local, *(entry.item for entry in batch.foreign if service.active)]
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
    price = service.save(invoice)
    owner = service.user(price)
    message = describe(owner, caption)
    return price, message
