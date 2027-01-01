"""Unverified callbacks stay in the caller even without a capture.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Was: clean = raw.strip()
# Now: clean = choose(raw, key=lambda x: x.name)
def show(item):
    raw = item.name
    clean = choose(raw, key=lambda x: x.name)
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Was: clean = raw.strip()
# Now: clean = sorted(raw, key=lambda x: x[0])
def show_2(item):
    raw = item.name
    clean = sorted(raw, key=lambda x: x[0])
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Was: clean = raw.strip()
# Now: clean = sorted(raw, key=lambda x=raw: x.name)
def show_3(item):
    raw = item.name
    clean = sorted(raw, key=lambda x=raw: x.name)
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Was: clean = raw.strip()
# Now: clean = sorted(raw, key=lambda x: x.name())
def show_4(item):
    raw = item.name
    clean = sorted(raw, key=lambda x: x.name())
    label = clean.title()
    return render(label)
