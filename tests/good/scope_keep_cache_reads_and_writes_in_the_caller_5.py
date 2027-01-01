"""Keep cache reads and writes in the caller.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


# Was: seen = set(entry.name for entry in item.entries or [])
# Was: return render(label, seen)
# Now: global normalized
# Now: return render(label)
def prepare(item):
    global normalized
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(label)
