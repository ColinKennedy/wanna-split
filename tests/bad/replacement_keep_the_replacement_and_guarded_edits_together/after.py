"""Keep the replacement and guarded edits together.

All guarded edits apply to the value returned by the first call.
"""


def publish(book, title, upper, trim):
    draft = book.current
    draft = _lines_9_18(draft, title, trim, upper)
    archive(book)
    return send(draft)


# WS202
def _lines_9_18(draft, title, trim, upper):
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    return draft
