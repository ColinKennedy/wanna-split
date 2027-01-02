"""Later loops can reuse the name of an earlier context target.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(rows, catalog):
    with updating():
        for key in rows:
            unregister(key)
    pending = _lines_11_21(catalog, rows)
    save(pending)


# WS201
def _lines_11_21(catalog, rows):
    pending = []
    for value in catalog.initial:
        if value.id in rows:
            pending.append(value)
    for key in rows:
        try:
            value = catalog[key]
        except KeyError:
            pass
        else:
            pending.append(value)
    return pending
