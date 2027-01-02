"""Only copies of nine lines earn more.

Copies of one operation, and neighbors that hand over a single value.

Only the second step includes the line that uses its list.
"""


def show(options):
    prepare()
    prepare()
    prepare()
    prepare()
    _lines_14_22(options)
    _lines_23_31(options)
    return options


# WS208
def _lines_14_22(options):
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
def _lines_23_31(options):
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        report(entry)
        report(parts)
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
