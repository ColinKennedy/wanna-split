"""A shadowed sort before the producer can retain its key.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""

# Was: observe(lambda: clean)
# Now: sorted = register
# Now: sorted(rows, key=lambda clean: clean.name)
sorted = register


def show(item):
    sorted(rows, key=lambda clean: clean.name)
    label = _lines_17_19(item)
    return render(label)


# WS201
def _lines_17_19(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label
