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


def prepare_2(item, rows):
    consume(set(row.name for row in rows if row.pop()))
    label = _lines_14_16(item)
    return render(label)


# WS201
def _lines_14_16(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label


def prepare_3(item, rows):
    consume(set(row.name for row in rows.pop() or []))
    label = _lines_22_24(item)
    return render(label)


# WS201
def _lines_22_24(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
