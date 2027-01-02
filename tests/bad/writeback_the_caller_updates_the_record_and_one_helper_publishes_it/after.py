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
