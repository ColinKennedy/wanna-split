"""An indexed store does not bring the object back.

Keep an object that cleans up after itself where its variable lives as long.  A
`TemporaryDirectory` deletes its folder when nothing refers to it anymore.
Hidden in a helper, that happens as soon as the helper returns. Each test pairs
such a range with one that differs only in what makes it safe.

The caller stores what the helper computes from its last local. That local is
an output of the lines before the store, but not of the helper.

``Was`` compares with ``update_rows`` in
bad/cleanup_an_indexed_store_does_not_bring_the_object_back.
"""


# Was: handle = spool(palette)
# Now: handle = SpooledTemporaryFile(palette)
def update_rows(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        space = width - len(pieces)
        handle = SpooledTemporaryFile(palette)
        for part in pieces:
            fragment = paint(part, space)
            handle.write(formatter(fragment))
        table[position] = formatter(handle)
