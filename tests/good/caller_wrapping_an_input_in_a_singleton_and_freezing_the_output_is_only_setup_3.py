"""Wrapping an input in a singleton and freezing the output is only setup.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``slots`` in
good/caller_wrapping_an_input_in_a_singleton_and_freezing_the_output_is_only_setup_2.py.
"""


# Was: items = (items,) if isinstance(items, Row) else items
# Now: items = [items] if isinstance(items, Row) else items
def slots(items):
    items = [items] if isinstance(items, Row) else items
    found = set()
    for item in items:
        for field in item.fields:
            found.update(parse(field))
    return frozenset(found)
