"""The caller updates the record and one helper publishes it.

Keep a write with its temporary receiver state and the original restoration.

Even a call on the same renderer can concern a different operation.
"""


def publish(renderer, book, values, total):
    values['total'] = total
    _lines_11_16(book, renderer, values)


# WS208
def _lines_11_16(book, renderer, values):
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)


# Was: renderer.prepare(book)
def publish_2(renderer, book, values, total):
    values['total'] = total
    _lines_22_26(book, renderer, values)


# WS208
def _lines_22_26(book, renderer, values):
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)


# Was: renderer.prepare(book)
# Now: renderer.audit(values)
def publish_3(renderer, book, values, total):
    values['total'] = total
    renderer.audit(values)
    _lines_34_38(book, renderer, values)


# WS208
def _lines_34_38(book, renderer, values):
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
