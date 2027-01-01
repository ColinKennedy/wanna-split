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
    label = _lines_18_21(item)
    return render(before, label)


# WS201
def _lines_18_21(item):
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return label


# Was: before = name
# Now: before = [name for name in item.rows]
def show_2(item):
    try:
        before = [name for name in item.rows]
    except NameError:
        before = None
    label = _lines_32_35(item)
    return render(before, label)


# WS201
def _lines_32_35(item):
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return label


# Was: before = name
# Now: before = None
# Now: for name in item.rows:
# Now: before = name
def show_3(item):
    try:
        before = None
        for name in item.rows:
            before = name
    except NameError:
        before = None
    label = _lines_50_53(item)
    return render(before, label)


# WS201
def _lines_50_53(item):
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return label
