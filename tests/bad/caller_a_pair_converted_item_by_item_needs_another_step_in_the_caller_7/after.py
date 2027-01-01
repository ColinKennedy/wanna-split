"""A pair converted item by item needs another step in the caller.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``group`` in
bad/caller_a_pair_converted_item_by_item_needs_another_step_in_the_caller.
"""


# Now: source.prepare()
def group(source):
    'Assign a position to every item.'
    source.prepare()
    ids = _lines_14_17(source)
    positions, groups = compress(ids, sort=source.sort)
    return normalize(positions), len(groups)


# WS201
def _lines_14_17(source):
    categories = source.categories
    items = source.items
    labels = assign(items, categories)
    ids = number(labels, source.sort)
    return ids
