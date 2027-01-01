"""Collecting items cannot hide a destructive read.

``Was`` compares with ``render`` in
good/scope_collecting_items_cannot_hide_a_destructive_read_4.py.
"""


# Was: entries = list(row.pop() for row in rows)
# Now: entries = set(row.name for row in rows if row.pop())
def render(rows):
    entries = set(row.name for row in rows if row.pop())
    normalized = clean(entries)
    label = normalized.name
    return display(label)
