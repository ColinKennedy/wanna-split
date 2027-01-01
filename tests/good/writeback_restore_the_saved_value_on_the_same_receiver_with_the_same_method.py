"""Restore the saved value on the same receiver with the same method.

Keep a write with its temporary receiver state and the original restoration.

``Was`` compares with ``publish`` in
bad/writeback_the_caller_updates_the_record_and_one_helper_publishes_it.
"""


# Was: previous = sheet.is_live()
# Now: previous = book.is_live()
def publish(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = book.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)


# Was: sheet.set_live(False)
# Now: book.set_live(False)
def publish_2(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    book.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)


# Was: sheet.set_live(previous)
# Now: book.set_live(previous)
def publish_3(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    book.set_live(previous)


# Was: sheet.set_live(previous)
# Now: sheet.set_visible(previous)
def publish_4(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_visible(previous)


# Was: sheet.set_live(previous)
# Now: sheet.set_live(not previous)
def publish_5(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(not previous)


# Was: sheet.set_live(previous)
# Now: sheet.set_live(True)
def publish_6(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(True)


# Now: return previous
def publish_7(renderer, book, values, total):
    values['total'] = total
    renderer.prepare(book)
    sheet = book.sheet(renderer.summary)
    previous = sheet.is_live()
    sheet.set_live(False)
    sheet.write(serialize(values))
    sheet.set_live(previous)
    return previous
