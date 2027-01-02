"""A late read can precede or follow the binding.

The callback stays at its original site, with its late-bound names.
"""


def show(item):
    observe(lambda: clean)
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)
