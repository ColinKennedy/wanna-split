"""Copies are cut the same way.

Copies of one operation, and neighbors that hand over a single value.

The names, the constant and the attribute of `options` differ.
"""


def run(options):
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
    added = list(output.items())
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
    removed = list(output.items())
    apply(options, added, removed)
