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
