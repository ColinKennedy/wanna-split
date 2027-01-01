"""Leave escaping and shadowed names or additional captures in place.

A terminal rewrite can own a local binding and every call of its closure.

``Was`` compares with ``index`` in
bad/closure_own_the_alias_callback_and_both_eager_rewrites_together.
"""


# Now: titles = book.more
def index(book):
    titles = book.more
    validate(book)
    titles = book.headings

    _lines_16_27(book, titles)


# WS212
def _lines_16_27(book, titles):
    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]
