"""Every alternative must collect a value from the same item.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.

``Was`` compares with ``fields`` in
bad/branch_collection_explicit_alternatives_on_the_item_can_build_a_list.
"""


# Was: names.add(group.title)
# Now: names.add(expand(group, recursive=True))
def labels(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(expand(group, recursive=True))
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names
