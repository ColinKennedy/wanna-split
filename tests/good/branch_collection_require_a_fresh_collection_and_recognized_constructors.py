"""Require a fresh collection and recognized constructors.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.
"""


# Was: names = set()
# Was: names = set()
# Now: names = cached
# Now: names = cached
def labels(batch):
    names = cached
    if batch.groups:
        names = cached
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names


# Was: names = set()
# Was: names = set()
# Now: names = set(seed)
# Now: names = set(seed)
def labels_2(batch):
    names = set(seed)
    if batch.groups:
        names = set(seed)
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names
