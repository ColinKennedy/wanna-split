"""Reusing a parameter or iteration name keeps the later calculation available.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``show`` in
good/forwarding_an_earlier_read_cannot_lose_its_local_binding.py.
"""


# Was: before = name
# Now: before = None
# Now: for name in item.rows:
# Now: before = name
def show(item):
    try:
        before = None
        for name in item.rows:
            before = name
    except NameError:
        before = None
    label = _lines_22_25(item)
    return render(before, label)


# WS201
def _lines_22_25(item):
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return label
