"""Unrelated callbacks and their parameters do not own caller locals.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


def show(item):
    label = _lines_11_13(item)
    return render(label, lambda target: target.apply(color), lambda out: out.apply(style))


# WS201
def _lines_11_13(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label
