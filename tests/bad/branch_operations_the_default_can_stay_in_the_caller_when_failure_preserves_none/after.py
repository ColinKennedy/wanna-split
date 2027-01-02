"""The default can stay in the caller when failure preserves none.

Leave selection in the caller, including enclosing loops and handlers.
"""


def measure(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        amount = _lines_14_21(source)
    return max(0, amount or 0)


# WS202
def _lines_14_21(source):
    amount = None
    try:
        key = source.key()
    except (NotFound, Unsupported):
        pass
    else:
        amount = lookup(key).size
        if source.stale:
            warn('stale')
    return amount
