"""Collecting items cannot hide a destructive read."""


def render(rows):
    entries = list(row.pop() for row in rows)
    normalized = clean(entries)
    label = normalized.name
    return display(label)


# Was: entries = list(row.pop() for row in rows)
# Now: entries = set(row.name for row in rows if row.pop())
def render_2(rows):
    entries = set(row.name for row in rows if row.pop())
    normalized = clean(entries)
    label = normalized.name
    return display(label)


# Was: entries = list(row.pop() for row in rows)
# Now: entries = set(row.name for row in rows.pop() or [])
def render_3(rows):
    entries = set(row.name for row in rows.pop() or [])
    normalized = clean(entries)
    label = normalized.name
    return display(label)
