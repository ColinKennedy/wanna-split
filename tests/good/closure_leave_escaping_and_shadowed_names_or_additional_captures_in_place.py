"""Leave escaping and shadowed names or additional captures in place.

A terminal rewrite can own a local binding and every call of its closure.

``Was`` compares with ``index`` in
bad/closure_own_the_alias_callback_and_both_eager_rewrites_together.
"""


# Now: return link
def index(book):
    validate(book)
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
    return link


# Now: inspect(titles)
def index_2(book):
    validate(book)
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
    inspect(titles)


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.intro = [(link, page) for title, page in book.intro]
def index_3(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link, page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.intro = [(invoke(link, title, page), page) for title, page in book.intro]
def index_4(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(invoke(link, title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.intro = [(link(titles, page), page) for title, page in book.intro]
def index_5(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(titles, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Now: callback = link
def index_6(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    callback = link
    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Now: titles = book.more
def index_7(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    titles = book.more
    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Now: titles = book.more
def index_8(book):
    titles = book.more
    validate(book)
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


# Now: link = book.lookup
def index_9(book):
    link = book.lookup
    validate(book)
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


# Was: validate(book)
# Now: book = normalize(book)
def index_10(book):
    book = normalize(book)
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


# Was: key, location = lookup(text, titles)
# Now: key, location = lookup(text, titles, context)
def index_11(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles, context)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: validate(book)
# Was: key, location = lookup(text, titles)
# Now: context = cache()
# Now: key, location = lookup(text, titles, context)
def index_12(book):
    context = cache()
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles, context)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.intro = [(link(title, page), page) for link, page in book.intro]
def index_13(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for link, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: key, location = lookup(text, titles)
# Now: key, location = chapter(text, titles)
def index_14(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = chapter(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: def link(text: str, page: int) -> str:
# Now: def link(text: str, page: titles) -> str:
def index_15(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: titles) -> str:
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


# Was: book.links.append((key, location, page))
# Now: book.headings.append((key, location, page))
def index_16(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.headings.append((key, location, page))
        return key

    book.intro = [(link(title, page), page) for title, page in book.intro]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Was: book.intro = [(link(title, page), page) for title, page in book.intro]
# Now: book.links = [(link(title, page), page) for title, page in book.links]
def index_17(book):
    validate(book)
    titles = book.headings

    def link(text: str, page: int) -> str:
        key, location = lookup(text, titles)
        if location is not None:
            book.links.append((key, location, page))
        return key

    book.links = [(link(title, page), page) for title, page in book.links]
    for chapter in book.chapters.values():
        chapter.notes = [
            (replace(note, title=link(note.title, page)), page)
            for note, page in chapter.notes
        ]


# Now: def other():
# Now: return titles
def index_18(book):
    def other():
        return titles
    validate(book)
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


def outer(lookup):
    def index(book):
        validate(book)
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
    
