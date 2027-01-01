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


# Was: entries = clean(options.deprecated)
# Now: entries = sort(options.deprecated)
def run_2(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_41_43(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    entries = sort(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_52_54(parts)
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    apply(options, added, removed)


# WS202
def _lines_41_43(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS202
def _lines_52_54(parts):
    names = parts[1:]
    if not names:
        raise ValueError('deprecated needs a name')
    return names


# Was: output[family].update(names)
# Now: output[family].add(names)
def run_3(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_69_71(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    entries = clean(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_80_82(parts)
        family = parse(family)
        output[family].add(names)
    removed = list(output.items())
    apply(options, added, removed)


# WS202
def _lines_69_71(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS202
def _lines_80_82(parts):
    names = parts[1:]
    if not names:
        raise ValueError('deprecated needs a name')
    return names


# Was: if not names:
# Now: if names:
def run_4(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_97_99(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    entries = clean(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_108_110(parts)
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    apply(options, added, removed)


# WS202
def _lines_97_99(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS202
def _lines_108_110(parts):
    names = parts[1:]
    if names:
        raise ValueError('deprecated needs a name')
    return names


# Was: removed = list(output.items())
# Now: removed = list(output.values())
def run_5(options):
    output = _lines_120_129(options)
    added = list(output.items())
    output = _lines_131_140(options)
    removed = list(output.values())
    apply(options, added, removed)


# WS201
def _lines_120_129(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = parts[1:]
        if not names:
            raise ValueError('requirements needs a name')
        family = parse(family)
        output[family].update(names)
    return output


# WS201
def _lines_131_140(options):
    entries = clean(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = parts[1:]
        if not names:
            raise ValueError('deprecated needs a name')
        family = parse(family)
        output[family].update(names)
    return output
