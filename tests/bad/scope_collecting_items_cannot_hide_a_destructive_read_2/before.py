"""Collecting items cannot hide a destructive read."""


def prepare(item, rows):
    consume(set(row.name for row in rows if row.pop()))
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
