"""An eager collection can read a fallback iterable in place."""


def prepare(item):
    label = _lines_5_7(item)
    seen = set(entry.name for entry in item.entries or [])
    return render(label, seen)


# WS201
def _lines_5_7(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
