"""The probe and all loops need independent bindings.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``pages`` in
bad/branch_bodies_delegate_entire_loop_bodies_including_the_last_alternatives.
"""


# Was: category = canonical(raw_category)
# Now: category = canonical(raw_stop)
def pages(stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = canonical(raw_stop)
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


# Was: category = canonical(raw_category)
# Now: category = canonical(raw_category, raw_stop)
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
            category = canonical(raw_category, raw_stop)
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


# Was: if stop >= 5:
# Now: if stop >= page:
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
                yield page, entry
    if stop >= page:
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


# Was: offset = 2
# Now: offset = page + 2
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
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = page + 2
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


# Was: offset = 2
# Now: offset = raw_stop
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
    if stop >= 5:
        # Longer documents start with a contents page.
        offset = raw_stop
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


# Was: raw_stop = refresh()
# Now: category = refresh()
def pages_6(stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                category = refresh()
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


# Now: finish()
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
    finish()
