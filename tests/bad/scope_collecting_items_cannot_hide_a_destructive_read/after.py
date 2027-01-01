"""Collecting items cannot hide a destructive read."""


def prepare(item, rows):
    consume(list(row.pop() for row in rows))
    label = _lines_6_8(item)
    return render(label)


# WS201
def _lines_6_8(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
