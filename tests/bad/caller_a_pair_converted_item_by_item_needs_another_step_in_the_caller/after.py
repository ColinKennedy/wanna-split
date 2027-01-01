"""A pair converted item by item needs another step in the caller.

A useful helper leaves another meaningful step in its caller.
"""


def group(source):
    'Assign a position to every item.'
    ids = _lines_9_12(source)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)


# WS201
def _lines_9_12(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    return ids


# Was: return normalize(positions), len(groups)
# Now: return len(groups), normalize(positions)
def group_2(source):
    'Assign a position to every item.'
    ids = _lines_21_24(source)
    positions, groups = compress(ids, sort=source.sort)
    return len(groups), normalize(positions)


# WS201
def _lines_21_24(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    return ids


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions, groups), len(groups)
def group_3(source):
    'Assign a position to every item.'
    groups, positions = _lines_33_37(source)
    return normalize(positions, groups), len(groups)


# WS201
def _lines_33_35(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    return labels


# WS213
def _lines_33_37(source):
    labels = _lines_33_35(source)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return (groups, positions)


# Was: return normalize(positions), len(groups)
# Now: return groups(positions), len(groups)
def group_4(source):
    'Assign a position to every item.'
    groups, positions = _lines_45_49(source)
    return groups(positions), len(groups)


# WS201
def _lines_45_47(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    return labels


# WS213
def _lines_45_49(source):
    labels = _lines_45_47(source)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return (groups, positions)


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions), len(groups) + 1
def group_5(source):
    'Assign a position to every item.'
    groups, positions = _lines_57_61(source)
    return normalize(positions), len(groups) + 1


# WS201
def _lines_57_59(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    return labels


# WS213
def _lines_57_61(source):
    labels = _lines_57_59(source)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return (groups, positions)


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions), count(groups, distinct=True)
def group_6(source):
    'Assign a position to every item.'
    groups, positions = _lines_69_73(source)
    return normalize(positions), count(groups, distinct=True)


# WS201
def _lines_69_71(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    return labels


# WS213
def _lines_69_73(source):
    labels = _lines_69_71(source)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return (groups, positions)


# Now: source.prepare()
def group_7(source):
    'Assign a position to every item.'
    source.prepare()
    ids = _lines_81_84(source)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)


# WS201
def _lines_81_84(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    return ids
