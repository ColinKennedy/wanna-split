"""An indexed store does not bring the object back.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

The caller stores what the helper computes from its last local. That local is
an output of the lines before the store, but not of the helper.
"""


def update_rows(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        _helper_result = _lines_17_23(formatter, palette, row, width)
        table[position] = _helper_result


# WS201
def _lines_17_23(formatter, palette, row, width):
    pieces = row.split()
    space = width - len(pieces)
    handle = spool(palette)
    for part in pieces:
        fragment = paint(part, space)
        handle.write(formatter(fragment))
    _helper_result = formatter(handle)
    return _helper_result
