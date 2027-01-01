"""A last step that needs more or nothing gets no credit.

Copies of one operation, and neighbors that hand over a single value.

This ending has nothing to do with the names.

``Was`` compares with ``summarize`` in
bad/steps_no_alternative_has_a_last_step_that_only_costs.
"""


# Was: if first in counts:
# Now: if first in limit:
def summarize(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    counts = _lines_21_36(limit, package)
    return counts


# WS201
def _lines_21_30(package):
    names = []
    for path in walk(package.root):
        try:
            text = read(path)
        except OSError:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
    return names


# WS201
def _lines_21_36(limit, package):
    names = _lines_21_30(package)
    counts = {}
    for name in names:
        first = name[0]
        if first in limit:
            continue
        counts[first] = name
    return counts


# Was: for name in names:
# Now: for name in NAMES:
def summarize_2(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    _lines_49_58(package)
    counts = _lines_59_64()
    return counts


# WS208
def _lines_49_58(package):
    names = []
    for path in walk(package.root):
        try:
            text = read(path)
        except OSError:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)


# WS201
def _lines_59_64():
    counts = {}
    for name in NAMES:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
