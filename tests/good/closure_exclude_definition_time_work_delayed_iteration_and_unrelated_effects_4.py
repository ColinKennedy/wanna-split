"""Exclude definition time work delayed iteration and unrelated effects.

A terminal rewrite can own a local binding and every call of its closure.

``Was`` compares with ``index`` in
bad/closure_own_the_alias_callback_and_both_eager_rewrites_together.
"""


# Was: def link(text: str, page: int) -> str:
# Now: def link(text: str, page: annotation()) -> str:
def index(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: annotation()) -> str:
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
