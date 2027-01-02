"""A few lines inside a with stay.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

The three results keep the `with` itself in the caller.
"""


def load(path):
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
    with open(path) as source:
        table = _lines_26_31(source)
        size = source.tell()
        mode = source.mode
    return table, size, mode


# WS201
def _lines_26_31(source):
    header = source.readline()
    names = header.split(',')
    rows = [row.split(',') for row in source]
    pairs = [zip(names, row) for row in rows]
    table = [dict(pair)
             for pair in pairs]
    return table
