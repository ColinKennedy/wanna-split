"""Sharing a loop or a condition does not connect three results.

One walk can produce a trail, the next search location and a final match.

The branch tests entry.folder, but its assignment ignores the match.

All three values come from the match, but the next lookup ignores the cursor.

``Was`` compares with ``browse`` in
bad/traversal_walk_includes_empty_path_defaults_and_leaves_the_display_choice_visible.
"""


# Was: selected = entry
# Now: selected = entries[0]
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
        selected = entries[0]
        trail.append(entry.label)
        if entry.folder is not None:
            cursor = entry.folder

    if selected is None:
        return index(root)
    if selected.is_folder:
        return listing(cursor, trail)
    return preview(selected, trail)
