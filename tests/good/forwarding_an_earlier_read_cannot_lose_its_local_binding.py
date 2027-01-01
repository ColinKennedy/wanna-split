"""An earlier read cannot lose its local binding.

Identify validation that belongs to a computed result, even without a private
local.

The original sees an unbound local even if a global name exists.
"""


def show(item):
    try:
        before = name
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)


# Was: before = name
# Now: before = lambda saved=name: saved
def show_2(item):
    try:
        before = lambda saved=name: saved
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)


# Was: before = name
# Now: before = [name for row in item.rows]
def show_3(item):
    try:
        before = [name for row in item.rows]
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)


# Was: before = name
# Now: before = min(row.value for row in name)
def show_4(item):
    try:
        before = min(row.value for row in name)
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)
