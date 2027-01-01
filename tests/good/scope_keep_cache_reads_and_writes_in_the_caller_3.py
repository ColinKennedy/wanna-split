"""Keep cache reads and writes in the caller.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""


def prepare(item):
    global cached
    if cached:
        return cached
    raw = item.name or cached
    normalized = raw.strip()
    label = normalized.upper()
    cached = label
    return render(label)
