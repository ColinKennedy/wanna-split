"""A call that counts its callers stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.
"""


def read_levels(entries):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    levels = {}
    for entry in entries:
        name, value = entry.split('=')
        key = name.strip()
        if value.isdigit():
            levels[key] = int(value)
        elif value in NAMES:
            levels[key] = NAMES[value]
        else:
            message = describe(key, value)
            warnings.warn(message, Warning)
    configure(levels)
    return levels
