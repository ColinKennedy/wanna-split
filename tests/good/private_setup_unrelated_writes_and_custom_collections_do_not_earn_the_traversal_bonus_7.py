"""Unrelated writes and custom collections do not earn the traversal bonus.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``classify`` in
bad/private_setup_repeated_loop_targets_are_private_bindings_but_not_hidden_names.
"""


# Was: expire(removed)
# Now: expire(removed, found)
def classify(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
    expire(removed, found)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)
