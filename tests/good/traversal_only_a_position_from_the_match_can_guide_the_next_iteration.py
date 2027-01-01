"""Only a position from the match can guide the next iteration.

One walk can produce a trail, the next search location and a final match.

``Was`` compares with ``browse`` in
bad/traversal_walk_includes_empty_path_defaults_and_leaves_the_display_choice_visible.
"""


# Was: for name in names:
# Was: if entry.folder is not None:
# Was: cursor = entry.folder
# Now: for cursor, name in names:
def browse(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for cursor, name in names:
        parent = cursor if cursor is not None else root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        entry = lookup(entries, key)
        if entry is None:
            raise LookupError(name, trail)
        selected = entry
        trail.append(entry.label)

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)


# Was: if entry.folder is not None:
# Was: cursor = entry.folder
# Now: if user.valid:
# Now: cursor = user.region
def browse_2(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for name in names:
        if user.valid:
            cursor = user.region
        parent = cursor if cursor is not None else root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        entry = lookup(entries, key)
        if entry is None:
            raise LookupError(name, trail)
        selected = entry
        trail.append(entry.label)

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)


# Was: parent = cursor if cursor is not None else root
# Was: raise LookupError(name, trail)
# Now: parent = root
# Now: raise LookupError(name, trail, cursor)
def browse_3(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for name in names:
        parent = root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        entry = lookup(entries, key)
        if entry is None:
            raise LookupError(name, trail, cursor)
        selected = entry
        trail.append(entry.label)
        if entry.folder is not None:
            cursor = entry.folder

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)


def browse_4(root, names, language, user):
    trail = []
    cursor = None
    selected = None
    for name in names:
        parent = cursor if cursor is not None else root
        entries = visible_children(parent, user)
        key = normalize(name, language)
        if user.valid:
            route = entries
        else:
            route = key
        entry = lookup(route)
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
