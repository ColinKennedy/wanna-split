"""A different step is not a copy.

Copies of one operation, and neighbors that hand over a single value.

``Was`` compares with ``run`` in
bad/steps_a_different_step_is_not_a_copy.
"""


# Was: entries = clean(options.deprecated)
# Now: entries = sort(options.deprecated)
def run(options):
    entries = clean(options.requirements)
    output = defaultdict(set)
    for entry in entries:
        parts = divide(entry)
        family = parts[0]
        names = _lines_18_20(parts)
        family = parse(family)
        output[family].update(names)
    added = list(output.items())
    entries = sort(options.deprecated)
    output = defaultdict(set)
    for text in entries:
        parts = divide(text)
        family = parts[0]
        names = _lines_29_31(parts)
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    apply(options, added, removed)


# WS202
def _lines_18_20(parts):
    names = parts[1:]
    if not names:
        raise ValueError('requirements needs a name')
    return names


# WS202
def _lines_29_31(parts):
    names = parts[1:]
    if not names:
        raise ValueError('deprecated needs a name')
    return names
