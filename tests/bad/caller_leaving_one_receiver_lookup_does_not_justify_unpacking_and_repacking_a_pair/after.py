"""Leaving one receiver lookup does not justify unpacking and repacking a pair.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``labels`` in
good/caller_leaving_one_receiver_lookup_does_not_justify_unpacking_and_repacking_a_pair.py.
"""


# Was: meta = obj.metadata()
# Now: meta = obj.metadata() if include else fallback()
def labels(obj, include):
    meta = obj.metadata() if include else fallback()
    titles, urls = _lines_14_22(include, meta)
    return titles, urls


# WS213
def _lines_14_22(include, meta):
    tag = Kind.TAG
    link = Kind.LINK
    titles = []
    urls = []
    for entry in meta.entries():
        if entry.kind == tag and not include:
            continue
        titles.append(entry.title)
        urls.append(entry.url if entry.kind == link else None)
    return (titles, urls)


# Now: if not meta:
# Now: raise ValueError()
def labels_2(obj, include):
    meta = obj.metadata()
    if not meta:
        raise ValueError()
    titles, urls = _lines_32_40(include, meta)
    return titles, urls


# WS213
def _lines_32_40(include, meta):
    tag = Kind.TAG
    link = Kind.LINK
    titles = []
    urls = []
    for entry in meta.entries():
        if entry.kind == tag and not include:
            continue
        titles.append(entry.title)
        urls.append(entry.url if entry.kind == link else None)
    return (titles, urls)
