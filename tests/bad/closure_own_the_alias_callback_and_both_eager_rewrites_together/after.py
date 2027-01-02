"""Own the alias callback and both eager rewrites together.

A terminal rewrite can own a local binding and every call of its closure.
"""


def index(book):
    validate(book)
    _lines_9_22(book)


# WS212
def _lines_9_22(book):
    titles = book.headings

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
