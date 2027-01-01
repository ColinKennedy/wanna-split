"""Unverified callbacks stay in the caller even without a capture.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""

# Was: observe(lambda: clean)
# Was: clean = raw.strip()
# Now: sorted = hold
# Now: clean = sorted(raw, key=lambda x: x.name)
sorted = hold


def show(item):
    raw = item.name
    clean = sorted(raw, key=lambda x: x.name)
    label = clean.title()
    return render(label)
