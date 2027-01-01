"""A comprehension target may write to another argument.

The caller retains every decision. A plan covers all corresponding bodies.
"""


def pages(stats, stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = canonical(raw_category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        offset = 1
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, [entry for stats.last in ((page, entry),)]
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, [entry for stats.last in ((page, entry),)]
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


def pages_2(stats, stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = canonical(raw_category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        offset = 1
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, [entry for stats[0] in ((page, entry),)]
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, [entry for stats[0] in ((page, entry),)]
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


def pages_3(stats, stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = canonical(raw_category)
    if 0 <= stop < 5:
        # The first page has a fixed heading.
        offset = 1
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, [entry for first, stats.last in ((page, entry),)]
    if stop >= 5:
        # Longer documents start with a contents page.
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
