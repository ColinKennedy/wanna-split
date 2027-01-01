"""An eager collection can read a fallback iterable in place."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name for entry in item.entries or [])
    return render(label, seen)
