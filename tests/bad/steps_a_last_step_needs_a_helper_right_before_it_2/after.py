"""A last step needs a helper right before it.

Copies of one operation, and neighbors that hand over a single value.

A line that stays in the caller comes between the two steps.

``Was`` compares with ``describe`` in
bad/steps_a_last_step_needs_a_helper_right_before_it.
"""


# Was: prepare()
# Now: package.close()
def describe(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_21_29(package)
    package.close()
    counts = {}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts


# WS201
def _lines_21_29(package):
    names = []
    for path in walk(package.root):
        text = read(path)
        if not text:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
    return names
