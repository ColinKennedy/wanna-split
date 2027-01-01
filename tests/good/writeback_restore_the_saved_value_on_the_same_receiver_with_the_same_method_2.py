"""Restore the saved value on the same receiver with the same method.

Keep a write with its temporary receiver state and the original restoration.

``Was`` compares with ``publish`` in
bad/writeback_the_caller_updates_the_record_and_one_helper_publishes_it.
"""


# Was: sheet.set_live(False)
# Now: book.set_live(False)
def publish(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    book.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
