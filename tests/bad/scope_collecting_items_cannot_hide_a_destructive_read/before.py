"""Collecting items cannot hide a destructive read."""


def prepare(item, rows):
    consume(list(row.pop() for row in rows))
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)


def prepare_2(item, rows):
    consume(set(row.name for row in rows if row.pop()))
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)


def prepare_3(item, rows):
    consume(set(row.name for row in rows.pop() or []))
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
