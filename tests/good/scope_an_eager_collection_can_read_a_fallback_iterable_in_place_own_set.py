"""An eager collection can read a fallback iterable in place.

``Was`` compares with ``prepare`` in
bad/scope_an_eager_collection_can_read_a_fallback_iterable_in_place.
"""

# Now: from helpers import store as set
from helpers import store as set


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    seen = set(entry.name for entry in item.entries or [])
    return render(label, seen)
