"""A replacement does not justify other effects or observable partial state.

All guarded edits apply to the value returned by the first call.

``Was`` compares with ``publish`` in
bad/replacement_keep_the_replacement_and_guarded_edits_together.
"""


# Was: draft = drafts.prepare(draft)
# Now: draft = draft
def publish(book, title, upper, trim):
    draft = book.current
    draft = draft
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft = drafts.prepare(draft)
# Now: draft = draft.clone()
def publish_2(book, title, upper, trim):
    draft = book.current
    draft = draft.clone()
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft = drafts.prepare(draft)
# Now: draft = drafts.pop(draft)
def publish_3(book, title, upper, trim):
    draft = book.current
    draft = drafts.pop(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft = drafts.prepare(draft)
# Now: draft = drafts.prepare(book)
def publish_4(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(book)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.preview = None
# Now: title.preview = None
def publish_5(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        title.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.preview = None
# Now: draft = None
def publish_6(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.preview = None
# Now: audit(draft)
def publish_7(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        audit(draft)
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.preview = None
# Now: draft.preview = registry.pop()
def publish_8(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = caption
        draft.preview = registry.pop()
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.pages[0] = caption
# Now: get_draft().pages[0] = caption
def publish_9(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        get_draft().pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.pages[0] = caption
# Now: active.pages[0] = caption
def publish_10(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        active.pages[0] = caption
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: draft.pages[0] = caption
# Now: draft.pages[0] = title
def publish_11(book, title, upper, trim):
    draft = book.current
    draft = drafts.prepare(draft)
    if title:
        if upper:
            caption = title.upper()
        else:
            caption = title.strip()
        draft.pages[0] = title
        draft.preview = None
    if trim:
        draft.pages[1:] = [page.strip() for page in draft.pages[1:]]
    archive(book)
    return send(draft)


# Was: archive(book)
# Now: archive(lambda: draft)
def publish_12(book, title, upper, trim):
    draft = book.current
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
    archive(lambda: draft)
    return send(draft)


def publish_13(book, title, upper, trim):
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
    finally:
        log(draft)
    archive(book)
    return send(draft)


def publish_14(book, title, upper, trim):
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


def publish_15(book, title, upper, trim):
    draft = book.current
    with guard():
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
    archive(book)
    return send(draft)
