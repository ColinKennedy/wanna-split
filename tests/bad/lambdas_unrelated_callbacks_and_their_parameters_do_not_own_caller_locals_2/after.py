"""Unrelated callbacks and their parameters do not own caller locals.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda raw, *, clean: (raw, clean))
def show(item):
    label = _lines_14_16(item)
    return render(label, lambda raw, *, clean: (raw, clean))


# WS201
def _lines_14_16(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label
