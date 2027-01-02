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
