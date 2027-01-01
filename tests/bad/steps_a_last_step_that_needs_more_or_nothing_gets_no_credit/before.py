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
    counts = {}
    for name in NAMES:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
