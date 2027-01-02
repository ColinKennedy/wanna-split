"""Walk includes empty path defaults and leaves the display choice visible.

One walk can produce a trail, the next search location and a final match.
"""


def browse(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for name in names:
        parent = cursor if cursor is not None else root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        entry = lookup(entries, key)
        if entry is None:
            raise LookupError(name, trail)
        selected = entry
        trail.append(entry.label)
        if entry.folder is not None:
            cursor = entry.folder

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)
