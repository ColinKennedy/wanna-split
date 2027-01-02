"""No eager argument after a suppressed write or deletion.

A manager may suppress an exception even when its name gives no hint.

If the context fails, the original parameter is still available.
"""


def render(source, order):
    with source:
        with trace() as stream:
            order = stream.read()
    with monitor():
        flush()
    text = _lines_15_17(order, source)
    return show(text)


# WS201
def _lines_15_17(order, source):
    items = collect(source)
    rows = [prepare(x, order) for x in items]
    text = join(rows)
    return text
