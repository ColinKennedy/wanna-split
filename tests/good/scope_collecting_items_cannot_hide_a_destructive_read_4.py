"""Collecting items cannot hide a destructive read."""


def render(rows):
    entries = list(row.pop() for row in rows)
    normalized = clean(entries)
    label = normalized.name
    return display(label)
