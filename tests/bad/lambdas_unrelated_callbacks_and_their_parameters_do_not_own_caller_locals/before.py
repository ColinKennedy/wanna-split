"""Unrelated callbacks and their parameters do not own caller locals.

The callback stays at its original site, with its late-bound names.

``Was`` compares with ``show`` in
good/lambdas_a_late_read_can_precede_or_follow_the_binding.py.
"""


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda clean: clean[0])
def show(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda clean: clean[0])


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda raw, *, clean: (raw, clean))
def show_2(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda raw, *, clean: (raw, clean))


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda: lambda raw: raw)
def show_3(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda: lambda raw: raw)


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda clean: lambda x=clean: x)
def show_4(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda clean: lambda x=clean: x)


# Was: observe(lambda: clean)
# Was: return render(label)
# Now: return render(label, lambda label=label: label)
def show_5(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda label=label: label)


def show_6(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label, lambda target: target.apply(color), lambda out: out.apply(style))
