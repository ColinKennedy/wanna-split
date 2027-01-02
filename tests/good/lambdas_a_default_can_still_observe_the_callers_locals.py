"""A default can still observe the callers locals.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda ns=locals(): ns)
def show(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda ns=locals(): ns)
