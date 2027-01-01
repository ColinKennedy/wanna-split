"""A late read can precede or follow the binding.

The callback stays at its original site, with its late-bound names.
"""


def show(item):
    observe(lambda: clean)
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda: clean)
def show_2(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda: clean)
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda target: target.apply(clean))
def show_3(item):
    observe(lambda target: target.apply(clean))
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda target: target.apply(clean))
def show_4(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda target: target.apply(clean))
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda: lambda: clean)
def show_5(item):
    observe(lambda: lambda: clean)
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda: lambda: clean)
def show_6(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda: lambda: clean)
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda: lambda clean=clean: clean)
def show_7(item):
    observe(lambda: lambda clean=clean: clean)
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda: lambda clean=clean: clean)
def show_8(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda: lambda clean=clean: clean)
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda x: [clean for y in x])
def show_9(item):
    observe(lambda x: [clean for y in x])
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda x: [clean for y in x])
def show_10(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda x: [clean for y in x])
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda x: x, lambda: clean)
def show_11(item):
    observe(lambda x: x, lambda: clean)
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    return render(label)


# Was: observe(lambda: clean)
# Now: observe(lambda x: x, lambda: clean)
def show_12(item):
    raw = item.name
    clean = raw.strip()
    label = clean.title()
    observe(lambda x: x, lambda: clean)
    return render(label)
