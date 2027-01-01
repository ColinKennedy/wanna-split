"""Only copies of nine lines earn more.

Copies of one operation, and neighbors that hand over a single value.

Only the second step includes the line that uses its list.
"""


def show(options):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            first.append(parts[0])
    apply(options, first)
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
    return options


def show_2(options):
    prepare()
    prepare()
    prepare()
    prepare()
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        report(entry)
        report(parts)
        if parts[1:]:
            first.append(parts[0])
    apply(options, first)
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        report(entry)
        report(parts)
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
    return options
