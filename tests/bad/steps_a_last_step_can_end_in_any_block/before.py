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
    first = min(names)
    rest = names[1:]
    if rest:
        total = len(rest)
        return combine(first, total)
    return first
