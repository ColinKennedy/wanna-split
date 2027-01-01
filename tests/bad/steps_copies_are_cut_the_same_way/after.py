"""Copies are cut the same way.

Copies of one operation, and neighbors that hand over a single value.

The names, the constant and the attribute of `options` differ.
"""


def run(options):
    added = _lines_10_20(options)
    removed = _lines_21_31(options)
    apply(options, added, removed)


# WS202
def _lines_15_17(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS201
def _lines_10_20(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_15_17(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    return added


# WS202
def _lines_26_28(parts):
    names = parts[1:]
    if not names:
        raise ValueError('deprecated needs a name')
    return names


# WS201
def _lines_21_31(options):
    entries = clean(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_26_28(parts)
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    return removed
