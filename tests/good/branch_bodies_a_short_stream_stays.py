"""A short stream stays.

A branch with few lines and few names of its own is easier to read where it is.
"""


def unique(items, key=None):
    seen = set()
    if key is None:
        for item in items:
            if item not in seen:
                seen.add(item)
                yield item
    else:
        for item in items:
            value = key(item)
            if value not in seen:
                seen.add(value)
                yield item
