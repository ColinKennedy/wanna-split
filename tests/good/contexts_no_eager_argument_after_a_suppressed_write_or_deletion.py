"""No eager argument after a suppressed write or deletion.

A manager may suppress an exception even when its name gives no hint.

If the context fails, the original parameter is still available.

``Was`` compares with ``render`` in
bad/contexts_no_eager_argument_after_a_suppressed_write_or_deletion.
"""


# Was: def render(source, order):
# Now: def render(source):
def render(source):
    with source:
        with trace() as stream:
            order = stream.read()
    with monitor():
        flush()
    items = collect(source)
    rows = [prepare(x, order) for x in items]
    text = join(rows)
    return show(text)


# Was: order = stream.read()
# Now: del order
def render_2(source, order):
    with source:
        with trace() as stream:
            del order
    with monitor():
        flush()
    items = collect(source)
    rows = [prepare(x, order) for x in items]
    text = join(rows)
    return show(text)


# Was: rows = [prepare(x, order) for x in items]
# Now: rows = [prepare(x, stream) for x in items]
def render_3(source, order):
    with source:
        with trace() as stream:
            order = stream.read()
    with monitor():
        flush()
    items = collect(source)
    rows = [prepare(x, stream) for x in items]
    text = join(rows)
    return show(text)
