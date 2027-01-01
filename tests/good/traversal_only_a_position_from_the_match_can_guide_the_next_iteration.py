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
