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
    first = _lines_18_23(options)
    apply(options, first)
    _lines_25_31(options)
    return options


# WS201
def _lines_18_23(options):
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            first.append(parts[0])
    return first


# WS208
def _lines_25_31(options):
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)


def show_2(options):
    prepare()
    prepare()
    prepare()
    prepare()
    _lines_40_48(options)
    _lines_49_57(options)
    return options


# WS208
def _lines_40_48(options):
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        report(entry)
        report(parts)
        if parts[1:]:
            first.append(parts[0])
    apply(options, first)


# WS208
def _lines_49_57(options):
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        report(entry)
        report(parts)
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
