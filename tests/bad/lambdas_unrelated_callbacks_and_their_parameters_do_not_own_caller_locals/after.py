"""Unrelated callbacks and their parameters do not own caller locals.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda clean: clean[0])
def show(item):
    label = _lines_14_16(item)
    return render(label, lambda clean: clean[0])


# WS201
def _lines_14_16(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda raw, *, clean: (raw, clean))
def show_2(item):
    label = _lines_24_26(item)
    return render(label, lambda raw, *, clean: (raw, clean))


# WS201
def _lines_24_26(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda: lambda raw: raw)
def show_3(item):
    label = _lines_34_36(item)
    return render(label, lambda: lambda raw: raw)


# WS201
def _lines_34_36(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda clean: lambda x=clean: x)
def show_4(item):
    label = _lines_44_46(item)
    return render(label, lambda clean: lambda x=clean: x)


# WS201
def _lines_44_46(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda label=label: label)
def show_5(item):
    label = _lines_54_56(item)
    return render(label, lambda label=label: label)


# WS201
def _lines_54_56(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label


def show_6(item):
    label = _lines_61_63(item)
    return render(label, lambda target: target.apply(color), lambda out: out.apply(style))


# WS201
def _lines_61_63(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return label
