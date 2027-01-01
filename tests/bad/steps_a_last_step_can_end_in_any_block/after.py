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


def summarize_2(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_41_50(package)
    return _lines_51_56(names)


# WS201
def _lines_41_50(package):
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
def _lines_51_56(names):
    try:
        first = min(names)
        rest = names[1:]
        return combine(first, rest)
    except ValueError:
        return None


def summarize_3(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_67_76(package)
    return _lines_77_82(names)


# WS201
def _lines_67_76(package):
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
def _lines_77_82(names):
    with open(TARGET) as target:
        first = min(names)
        rest = names[1:]
        size = len(rest)
        target.write(first)
        return combine(first, size)


def summarize_4(package, limit):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    names = _lines_93_102(package)
    return _lines_103_108(names)


# WS201
def _lines_93_102(package):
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
def _lines_103_108(names):
    first = min(names)
    rest = names[1:]
    if rest:
        total = len(rest)
        return combine(first, total)
    return first
