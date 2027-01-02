"""A late read can precede or follow the binding.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Now: observe(lambda target: target.apply(clean))
def show(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda target: target.apply(clean))
    return render(label)
