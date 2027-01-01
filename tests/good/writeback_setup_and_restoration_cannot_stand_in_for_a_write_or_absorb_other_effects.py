"""Setup and restoration cannot stand in for a write or absorb other effects.

Keep a write with its temporary receiver state and the original restoration.

``Was`` compares with ``publish`` in
bad/writeback_the_caller_updates_the_record_and_one_helper_publishes_it.
"""


# Was: sheet.write(serialize(values))
def publish(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.set_live(previous)


# Was: sheet.write(serialize(values))
# Now: sheet.refresh()
def publish_2(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.refresh()
    sheet.set_live(previous)


# Was: sheet.write(serialize(values))
# Now: sheet.write('')
def publish_3(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write('')
    sheet.set_live(previous)


# Was: sheet.write(serialize(values))
# Now: book.write(serialize(values))
def publish_4(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    book.write(serialize(values))
    sheet.set_live(previous)


# Now: audit(values)
def publish_5(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    audit(values)
    sheet.write(serialize(values))
    sheet.set_live(previous)


# Was: values['total'] = total
def publish_6(renderer, book, values, total):
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
