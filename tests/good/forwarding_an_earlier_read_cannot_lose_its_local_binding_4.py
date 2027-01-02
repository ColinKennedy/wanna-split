"""An earlier read cannot lose its local binding.

Identify validation that belongs to a computed result, even without a private
local.

The original sees an unbound local even if a global name exists.

``Was`` compares with ``show`` in
good/forwarding_an_earlier_read_cannot_lose_its_local_binding.py.
"""


# Was: before = name
# Now: before = min(row.value for row in name)
def show(item):
    try:
        before = min(row.value for row in name)
    except NameError:
        before = None
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    return render(before, label)
