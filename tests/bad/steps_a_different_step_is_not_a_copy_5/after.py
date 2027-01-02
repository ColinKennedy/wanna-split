"""A different step is not a copy.

Copies of one operation, and neighbors that hand over a single value.

``Was`` compares with ``run`` in
bad/steps_a_different_step_is_not_a_copy.
"""


# Was: removed = list(output.items())
# Now: removed = list(output.values())
def run(options):
    output = _lines_13_22(options)
    added = list(output.items())
    output = _lines_24_33(options)
    removed = list(output.values())
    apply(options, added, removed)


# WS201
def _lines_13_22(options):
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
def _lines_24_33(options):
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
