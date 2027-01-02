"""An unusual branch does not hold back the others.

The caller retains every decision. Each branch is judged by itself.

``Was`` compares with ``pages`` in
bad/branch_bodies_delegate_entire_loop_bodies_including_the_last_alternatives.
"""


# Was: yield page, entry
# Was: yield page, entry
# Now: next_page = yield page, entry
# Now: next_page = yield page, entry
def pages(stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        stop, category = _lines_17_24(stop, category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        yield from _lines_27_31(stop, category)
    if stop >= 5:
        # Longer documents start with a contents page.
        yield from _lines_34_44(stop, category)


# WS213
def _lines_17_24(stop, category):
    raw_stop, raw_category = limits()
    if stop is None:
        stop = int(raw_stop)
        if stop < 0:
            raw_stop = refresh()
            stop = int(raw_stop)
    if category is None:
        category = canonical(raw_category)
    return (stop, category)


# WS211
def _lines_27_31(stop, category):
    offset = 1
    for page in range(stop):
        entries = select(page + offset, category)
        for entry in entries:
            next_page = yield page, entry


# WS211
def _lines_34_44(stop, category):
    offset = 2
    for page in range(stop):
        entries = select(page + offset, category)
        for entry in entries:
            next_page = yield page, entry
    if category == "preview":
        for page in range(3):
            yield page, "preview"
    else:
        for page in range(4):
            yield page, "archived"
