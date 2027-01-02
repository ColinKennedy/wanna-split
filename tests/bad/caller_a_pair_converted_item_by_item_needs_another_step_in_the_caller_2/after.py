"""A pair converted item by item needs another step in the caller.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``group`` in
bad/caller_a_pair_converted_item_by_item_needs_another_step_in_the_caller.
"""


# Was: return normalize(positions), len(groups)
# Now: return len(groups), normalize(positions)
def group(source):
    'Assign a position to every item.'
    ids = _lines_14_17(source)
    positions, groups = compress(ids, sort=source.sort)
    return len(groups), normalize(positions)


# WS201
def _lines_14_17(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    return ids
