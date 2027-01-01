"""A call that counts its callers stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

``Was`` compares with ``read_levels`` in
bad/caller_rules_a_call_that_counts_its_callers_stays.
"""


# Was: warnings.warn(message, Warning)
# Now: warnings.warn(message, Warning, stacklevel=2)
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
            warnings.warn(message, Warning, stacklevel=2)
    configure(levels)
    return levels


# Was: warnings.warn(message, Warning)
# Now: warnings.warn(message, Warning, 2)
def read_levels_2(entries):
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
            warnings.warn(message, Warning, 2)
    configure(levels)
    return levels


# Was: warnings.warn(message, Warning)
# Now: report(message, sys._getframe())
def read_levels_3(entries):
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
            report(message, sys._getframe())
    configure(levels)
    return levels
