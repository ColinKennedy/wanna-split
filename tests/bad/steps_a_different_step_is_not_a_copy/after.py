"""A different step is not a copy.

Copies of one operation, and neighbors that hand over a single value.
"""


def run(options):
    added = _lines_8_18(options)
    removed = _lines_19_29(options)
    apply(options, added, removed)


# WS202
def _lines_13_15(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS201
def _lines_8_18(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_13_15(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    return added


# WS202
def _lines_24_26(parts):
    names = parts[1:]
    if not names:
        raise ValueError('deprecated needs a name')
    return names


# WS201
def _lines_19_29(options):
    entries = clean(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_24_26(parts)
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    return removed
