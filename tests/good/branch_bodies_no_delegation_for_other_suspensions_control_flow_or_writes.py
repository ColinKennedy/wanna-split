"""No delegation for other suspensions control flow or writes.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``pages`` in
bad/branch_bodies_delegate_entire_loop_bodies_including_the_last_alternatives.
"""


# Was: def pages(stop=None, category=None):
# Now: async def pages(stop=None, category=None):
async def pages(stop=None, category=None):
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
                yield page, entry
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Was: yield page, entry
# Was: yield page, entry
# Now: next_page = yield page, entry
# Now: next_page = yield page, entry
def pages_2(stop=None, category=None):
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
                next_page = yield page, entry
    if stop >= 5:
        # Longer documents start with a contents page.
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


# Was: yield page, entry
# Was: yield page, entry
# Now: yield from entry
# Now: yield from entry
def pages_3(stop=None, category=None):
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
                yield from entry
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield from entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Now: return
# Now: return
def pages_4(stop=None, category=None):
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
                yield page, entry
                return
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
                return
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Now: break
# Now: break
def pages_5(stop=None, category=None):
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
                yield page, entry
                break
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
                break
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Now: category = entry
# Now: category = entry
def pages_6(stop=None, category=None):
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
                yield page, entry
                category = entry
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
                category = entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Now: entry.seen = True
# Now: entry.seen = True
def pages_7(stop=None, category=None):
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
                yield page, entry
                entry.seen = True
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
                entry.seen = True
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Was: yield page, entry
# Was: yield page, entry
# Now: yield page, (last := entry)
# Now: yield page, (last := entry)
def pages_8(stop=None, category=None):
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
                yield page, (last := entry)
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, (last := entry)
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Was: yield page, entry
# Was: yield page, entry
# Now: yield page, entry, locals()
# Now: yield page, entry, locals()
def pages_9(stop=None, category=None):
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
                yield page, entry, locals()
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry, locals()
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Was: yield page, entry
# Was: yield page, entry
# Now: yield page, pages(entry)
# Now: yield page, pages(entry)
def pages_10(stop=None, category=None):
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
                yield page, pages_10(entry)
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, pages_10(entry)
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Now: yield offset
def pages_11(stop=None, category=None):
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
                yield page, entry
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        yield offset
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"


# Was: if stop >= 5:
# Now: elif stop >= 5:
def pages_12(stop=None, category=None):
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
                yield page, entry
    elif stop >= 5:
        # Longer documents start with a contents page.
        offset = 2
        for page in range(stop):
            entries = select(page + offset, category)
            for entry in entries:
                yield page, entry
        if category == "preview":
            for page in range(3):
                yield page, "preview"
        else:
            for page in range(4):
                yield page, "archived"
