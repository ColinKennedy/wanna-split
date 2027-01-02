"""A last step can end in any block.

Copies of one operation, and neighbors that hand over a single value.
"""


def summarize(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_15_24(package)
    return _lines_25_30(names)


# WS201
def _lines_15_24(package):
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
def _lines_25_30(names):
    with open(TARGET) as target:
        first = min(names)
        rest = names[1:]
        size = len(rest)
        target.write(first)
        return combine(first, size)
