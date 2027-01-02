"""Reusing a parameter or iteration name keeps the later calculation available.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``show`` in
good/forwarding_an_earlier_read_cannot_lose_its_local_binding.py.
"""


# Was: def show(item):
# Now: def show(item, name):
def show(item, name):
    try:
        before = name
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)
