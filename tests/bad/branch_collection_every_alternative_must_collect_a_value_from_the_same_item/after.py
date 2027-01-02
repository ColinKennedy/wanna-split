"""Every alternative must collect a value from the same item.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.
"""


# Was: names.add(group.title)
# Now: names.add((last := group.title))
def labels(batch):
    names = set()
    if batch.groups:
        names = _lines_15_20(batch)
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# WS201
def _lines_15_20(batch):
    names = set()
    for group in batch.groups:
        try:
            names.add((last := group.title))
        except AttributeError:
            names.update(expand(group, recursive=True))
    return names
