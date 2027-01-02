"""No alternative has a last step that only costs.

Copies of one operation, and neighbors that hand over a single value.
"""


def summarize(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_14_23(package)
    return _lines_24_30(names)


# WS201
def _lines_14_23(package):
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


# WS205
def _lines_24_30(names):
    counts = {}
    for name in names:
        first = name[0]
        if first in counts:
            continue
        counts[first] = name
    return counts
