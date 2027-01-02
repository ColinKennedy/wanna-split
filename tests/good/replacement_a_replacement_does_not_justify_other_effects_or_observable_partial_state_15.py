"""A replacement does not justify other effects or observable partial state.

All guarded edits apply to the value returned by the first call.

``Was`` compares with ``publish`` in
bad/replacement_keep_the_replacement_and_guarded_edits_together.
"""


def publish(book, title, upper, trim):
    draft = book.current
    try:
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
    except ValueError:
        log(draft)
    archive(book)
    return send(draft)
