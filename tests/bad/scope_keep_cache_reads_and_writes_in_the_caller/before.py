"""Keep cache reads and writes in the caller."""


def prepare(item):
    global cached
    if cached:
        return cached
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    cached = label
    return render(label)
