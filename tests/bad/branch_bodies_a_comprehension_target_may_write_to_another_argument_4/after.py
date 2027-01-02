"""A comprehension target may write to another argument.

The caller retains every decision. Each branch is judged by itself.
"""


def pages(stats, stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        stop, category = _lines_10_17(stop, category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        yield from _lines_20_24(stats, stop, category)
    if stop >= 5:
        # Longer documents start with a contents page.
        yield from _lines_27_37(stats, stop, category)


# WS213
def _lines_10_17(stop, category):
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
def _lines_20_24(stats, stop, category):
    offset = 1
    for page in range(stop):
        entries = select(page + offset, category)
        for entry in entries:
            yield page, entry, [entry for first, stats.last in ((page, entry),)]


# WS211
def _lines_27_37(stats, stop, category):
    offset = 2
    for page in range(stop):
        entries = select(page + offset, category)
        for entry in entries:
            yield page, entry, [entry for first, stats.last in ((page, entry),)]
    if category == "preview":
        for page in range(3):
            yield page, "preview"
    else:
        for page in range(4):
            yield page, "archived"
