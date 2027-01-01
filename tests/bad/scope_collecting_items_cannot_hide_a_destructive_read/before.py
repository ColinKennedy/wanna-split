"""Collecting items cannot hide a destructive read."""


def prepare(item, rows):
    consume(list(row.pop() for row in rows))
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
