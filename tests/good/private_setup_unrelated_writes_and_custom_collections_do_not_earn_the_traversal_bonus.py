"""Unrelated writes and custom collections do not earn the traversal bonus.

The caller can forget how a local collection or prepared call was built.

``Was`` compares with ``classify`` in
bad/private_setup_repeated_loop_targets_are_private_bindings_but_not_hidden_names.
"""


# Was: removed = set()
# Now: removed = state
def classify(rows, options, more):
    removed = state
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


# Was: removed = set()
# Now: removed = custom()
def classify_2(rows, options, more):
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


# Was: removed.add(row.name)
# Now: removed.add(options)
def classify_3(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(options)
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)


# Was: removed.add(row.name)
# Now: removed.add(row.pop())
def classify_4(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.pop())
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)


# Now: publish(row)
def classify_5(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
            publish(row)
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)


# Now: row.active = False
def classify_6(rows, options, more):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
            row.active = False
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)


# Was: expire(removed)
# Now: expire(removed, found)
def classify_7(rows, options, more):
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
