"""A pair converted item by item needs another step in the caller.

A useful helper leaves another meaningful step in its caller.
"""


def group(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)
