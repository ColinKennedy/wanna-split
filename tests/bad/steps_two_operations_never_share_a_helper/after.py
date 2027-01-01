"""Two operations never share a helper.

Copies of one operation, and neighbors that hand over a single value.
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
    first = _lines_16_21(options)
    apply(options, first)
    _lines_23_29(options)
    return options


# WS201
def _lines_16_21(options):
    entries = clean(options.added)
    first = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            first.append(parts[0])
    return first


# WS208
def _lines_23_29(options):
    entries = clean(options.removed)
    second = []
    for entry in entries:
        parts = entry.split('=')
        if parts[1:]:
            second.append(parts[0])
    apply(options, second)
