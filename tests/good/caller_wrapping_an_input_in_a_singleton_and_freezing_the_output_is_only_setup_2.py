"""Wrapping an input in a singleton and freezing the output is only setup.

A useful helper leaves another meaningful step in its caller.
"""


def slots(items):
    items = (items,) if isinstance(items, Row) else items
    found = set()
    for item in items:
        for field in item.fields:
            found.update(parse(field))
    return frozenset(found)
