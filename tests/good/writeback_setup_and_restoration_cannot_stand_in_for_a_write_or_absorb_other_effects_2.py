"""Setup and restoration cannot stand in for a write or absorb other effects.

Keep a write with its temporary receiver state and the original restoration.

``Was`` compares with ``publish`` in
bad/writeback_the_caller_updates_the_record_and_one_helper_publishes_it.
"""


# Was: sheet.write(serialize(values))
# Now: sheet.refresh()
def publish(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.refresh()
    sheet.set_live(previous)
