"""Keep cache reads and writes in the caller."""


def prepare(item):
    global cached
    if cached:
        return cached
    label = _lines_8_10(item)
    cached = label
    return render(label)


# WS201
def _lines_8_10(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
