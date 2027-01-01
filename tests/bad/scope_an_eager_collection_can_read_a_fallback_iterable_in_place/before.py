"""An eager collection can read a fallback iterable in place."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = list(entry.name for entry in item.entries or [])
def prepare_2(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = list(entry.name for entry in item.entries or [])
    return render(label, seen)
