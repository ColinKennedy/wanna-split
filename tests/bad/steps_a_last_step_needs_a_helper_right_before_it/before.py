"""A last step needs a helper right before it.

Copies of one operation, and neighbors that hand over a single value.

A line that stays in the caller comes between the two steps.
"""


def describe(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = []
    for path in walk(package.root):
        text = read(path)
        if not text:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
    counts = {}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts


# Was: prepare()
# Now: package.close()
def describe_2(package):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = []
    for path in walk(package.root):
        text = read(path)
        if not text:
            continue
        for word in text.split():
            name = word.lower()
            if name not in SKIPPED:
                names.append(name)
    package.close()
    counts = {}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
