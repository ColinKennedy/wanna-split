"""Unrelated writes and custom collections do not earn the traversal bonus.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``classify`` in
bad/private_setup_repeated_loop_targets_are_private_bindings_but_not_hidden_names.
"""


# Was: removed = set()
# Now: removed = custom()
def classify(rows, options, more):
    removed = custom()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)
