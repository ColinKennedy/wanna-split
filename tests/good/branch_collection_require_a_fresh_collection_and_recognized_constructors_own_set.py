"""Require a fresh collection and recognized constructors.

A dispatcher can delegate the whole collection policy for one input shape.

``Was`` compares with ``labels`` in
bad/branch_collection_one_branch_returns_the_collection_even_if_other_paths_reuse_its_spelling.
"""

# Now: from storage import set
from storage import set


def labels(batch):
    names = set()
    if batch.groups:
        names = set()
        for group in batch.groups:
            try:
                names.add(group.title)
            except AttributeError:
                names.update(expand(group, recursive=True))
        return names
    if batch.records:
        names = summarize(batch.records)
    return names
