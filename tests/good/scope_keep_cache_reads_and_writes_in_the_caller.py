"""Keep cache reads and writes in the caller.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


def prepare(item):
    global cached
    if cached:
        return cached
    raw = cached.name
    normalized = raw.strip()
    label = normalized.upper()
    cached = label
    return render(label)


def prepare_2(item):
    global cached
    if cached:
        return cached
    raw = item.name or cached
    normalized = raw.strip()
    label = normalized.upper()
    cached = label
    return render(label)


def prepare_3(item):
    global cached
    if cached:
        return cached
    raw = cached(item)
    normalized = raw.strip()
    label = normalized.upper()
    cached = label
    return render(label)


# Was: seen = set(entry.name for entry in item.entries or [])
# Was: return render(label, seen)
# Now: global normalized
# Now: return render(label)
def prepare_4(item):
    global normalized
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
