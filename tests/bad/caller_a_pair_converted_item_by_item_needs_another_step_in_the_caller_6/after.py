"""A pair converted item by item needs another step in the caller.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``group`` in
bad/caller_a_pair_converted_item_by_item_needs_another_step_in_the_caller.
"""


# Was: return normalize(positions), len(groups)
# Now: return normalize(positions), count(groups, distinct=True)
def group(source):
    'Assign a position to every item.'
    groups, positions = _lines_14_18(source)
    return normalize(positions), count(groups, distinct=True)


# WS201
def _lines_14_16(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    return labels


# WS213
def _lines_14_18(source):
    labels = _lines_14_16(source)
    ids = number(labels, source.sort)
    positions, groups = compress(ids, sort=source.sort)
    return (groups, positions)
