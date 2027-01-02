"""One branch returns the collection even if other paths reuse its spelling.

A dispatcher can delegate the whole collection policy for one input shape.
"""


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
