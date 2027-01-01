"""A different step is not a copy.

Copies of one operation, and neighbors that hand over a single value.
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


# Was: entries = clean(options.deprecated)
# Now: entries = sort(options.deprecated)
def run_2(options):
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
    entries = sort(options.deprecated)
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


# Was: output[family].update(names)
# Now: output[family].add(names)
def run_3(options):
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
        output[family].add(names)
    removed = list(output.items())
    apply(options, added, removed)


# Was: if not names:
# Now: if names:
def run_4(options):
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
        if names:
            raise ValueError('deprecated needs a name')
        family = parse(family)
        output[family].update(names)
    removed = list(output.items())
    apply(options, added, removed)


# Was: removed = list(output.items())
# Now: removed = list(output.values())
def run_5(options):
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
    removed = list(output.values())
    apply(options, added, removed)
