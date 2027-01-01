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
