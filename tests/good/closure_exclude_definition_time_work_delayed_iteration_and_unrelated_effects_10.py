"""Exclude definition time work delayed iteration and unrelated effects.

A terminal rewrite can own a local binding and every call of its closure.

``Was`` compares with ``index`` in
bad/closure_own_the_alias_callback_and_both_eager_rewrites_together.
"""


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.intro = ((link(title, page), page) for title, page in book.intro)
def index(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = ((link(title, page), page) for title, page in book.intro)
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]
