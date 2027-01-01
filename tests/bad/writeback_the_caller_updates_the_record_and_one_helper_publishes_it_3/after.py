"""The caller updates the record and one helper publishes it.

Keep a write with its temporary receiver state and the original restoration.

Even a call on the same renderer can concern a different operation.

``Was`` compares with ``publish`` in
bad/writeback_the_caller_updates_the_record_and_one_helper_publishes_it.
"""


# Was: renderer.prepare(book)
# Now: renderer.audit(values)
def publish(renderer, book, values, total):
    values['total'] = total
    renderer.audit(values)
    _lines_17_21(book, renderer, values)


# WS208
def _lines_17_21(book, renderer, values):
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
