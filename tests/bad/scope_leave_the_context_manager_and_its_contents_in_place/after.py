"""Leave the context manager and its contents in place.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


# Was: seen = set(entry.name for entry in item.entries or [])
# Was: return render(label, seen)
# Now: with report():
# Now: return render(label)
def prepare(item):
    label = _lines_13_15(item)
    with report():
        return render(label)


# WS201
def _lines_13_15(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
