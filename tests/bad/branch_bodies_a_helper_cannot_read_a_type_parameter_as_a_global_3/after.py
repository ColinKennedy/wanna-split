"""A helper cannot read a type parameter as a global.

The caller retains every decision. Each branch is judged by itself.

``Was`` compares with ``pages`` in
bad/branch_bodies_delegate_entire_loop_bodies_including_the_last_alternatives.
"""


class Pages[T]:
    def pages(self, stop=None, category=None):
        """Yield rows up to the requested page."""
        if stop is None or category is None:
            stop, category = _lines_14_21(stop, category)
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


# WS213
def _lines_14_21(stop, category):
    raw_stop, raw_category = limits()
    if stop is None:
        stop = int(raw_stop)
        if stop < 0:
            raw_stop = refresh()
            stop = int(raw_stop)
    if category is None:
        category = canonical(raw_category)
    return (stop, category)
