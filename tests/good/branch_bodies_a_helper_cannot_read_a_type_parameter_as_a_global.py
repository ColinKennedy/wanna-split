"""A helper cannot read a type parameter as a global.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``pages`` in
bad/branch_bodies_delegate_entire_loop_bodies_including_the_last_alternatives.
"""


# Was: def pages(stop=None, category=None):
# Was: category = canonical(raw_category)
# Now: def pages[T](stop=None, category=None):
# Now: category = (T, raw_category)
def pages[T](stop=None, category=None):
    """Yield rows up to the requested page."""
    if stop is None or category is None:
        raw_stop, raw_category = limits()
        if stop is None:
            stop = int(raw_stop)
            if stop < 0:
                raw_stop = refresh()
                stop = int(raw_stop)
        if category is None:
            category = (T, raw_category)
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


class Pages[T]:
    def pages(self, stop=None, category=None):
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
                    yield page, entry, T
        if stop >= 5:
            # Longer documents start with a contents page.
            offset = 2
            for page in range(stop):
                entries = select(page + offset, category)
                for entry in entries:
                    yield page, entry, T
            if category == "preview":
                for page in range(3):
                    yield page, "preview"
            else:
                for page in range(4):
                    yield page, "archived"
    
