"""An eager collection can read a fallback iterable in place.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


# Was: def prepare(item):
# Now: def prepare(item, set):
def prepare(item, set):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = set((raw := entry.name) for entry in item.entries or [])
def prepare_2(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set((raw := entry.name) for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = set(entry.name + raw for entry in item.entries or [])
def prepare_3(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name + raw for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = set(entry.name for entry in (item for _ in records))
def prepare_4(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name for entry in (item for _ in records))
    return render(label, seen)


# Was: def prepare(item):
# Was: seen = set(entry.name for entry in item.entries or [])
# Now: def prepare(item, list):
# Now: seen = list(entry.name for entry in item.entries or [])
def prepare_5(item, list):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = list(entry.name for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = list((raw := entry.name) for entry in item.entries or [])
def prepare_6(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = list((raw := entry.name) for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = list(entry.name + raw for entry in item.entries or [])
def prepare_7(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = list(entry.name + raw for entry in item.entries or [])
    return render(label, seen)


# Was: seen = set(entry.name for entry in item.entries or [])
# Now: seen = list(entry.name for entry in (item for _ in records))
def prepare_8(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = list(entry.name for entry in (item for _ in records))
    return render(label, seen)
