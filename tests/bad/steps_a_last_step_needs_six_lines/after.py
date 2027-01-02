"""A last step needs six lines.

Copies of one operation, and neighbors that hand over a single value.

``Was`` compares with ``summarize`` in
bad/steps_no_alternative_has_a_last_step_that_only_costs.
"""


# Was: if first in counts:
# Was: continue
# Now: prepare()
# Now: prepare()
def summarize(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    counts = _lines_23_36(package)
    return counts


# WS201
def _lines_23_32(package):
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
def _lines_23_36(package):
    names = _lines_23_32(package)
    counts = {}
    for name in names:
        first = name[0]
        counts[first] = name
    return counts
