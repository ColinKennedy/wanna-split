"""Leave the context manager and its contents in place.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


# Was: seen = set(entry.name for entry in item.entries or [])
# Was: return render(label, seen)
# Now: with report():
# Now: return render(label)
def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    with report():
        return render(label)
