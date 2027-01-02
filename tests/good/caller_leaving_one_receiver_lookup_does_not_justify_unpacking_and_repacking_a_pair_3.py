"""Leaving one receiver lookup does not justify unpacking and repacking a pair.

A useful helper leaves another meaningful step in its caller.
"""


def labels(obj, include):
    meta = obj.metadata()
    tag = Kind.TAG
    link = Kind.LINK
    titles = []
    urls = []
    for entry in meta.entries():
        if entry.kind == tag and not include:
            continue
        titles.append(entry.title)
        urls.append(entry.url if entry.kind == link else None)
    return titles, urls
