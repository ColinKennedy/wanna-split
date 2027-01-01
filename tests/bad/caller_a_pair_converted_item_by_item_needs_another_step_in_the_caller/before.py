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


# Was: return normalize(positions), len(groups)
# Now: return len(groups), normalize(positions)
def group_2(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return len(groups), normalize(positions)


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions, groups), len(groups)
def group_3(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions, groups), len(groups)


# Was: return normalize(positions), len(groups)
# Now: return groups(positions), len(groups)
def group_4(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return groups(positions), len(groups)


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions), len(groups) + 1
def group_5(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups) + 1


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions), count(groups, distinct=True)
def group_6(source):
    'Assign a position to every item.'
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), count(groups, distinct=True)


# Now: source.prepare()
def group_7(source):
    'Assign a position to every item.'
    source.prepare()
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)
