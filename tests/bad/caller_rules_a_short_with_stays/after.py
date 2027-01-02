"""A short with stays.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

The same code on one more line.

``Was`` compares with ``load`` in
good/caller_rules_a_short_with_stays_2.py.
"""


# Was: prepare()
# Was: check(names, rows, options)
# Now: check(
# Now: names, rows, options)
def load(path, options):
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
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    _lines_34_39(options, path)
    options.close()
    return options


# WS208
def _lines_34_39(options, path):
    with open(path) as source:
        header = source.readline()
        names = header.split(',')
        rows = [row.split(',') for row in source]
        check(
            names, rows, options)
