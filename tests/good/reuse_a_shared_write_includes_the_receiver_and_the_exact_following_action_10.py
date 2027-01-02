"""A shared write includes the receiver and the exact following action.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``restore`` in
bad/reuse_repeated_updates_take_different_owners_and_finish_each_before_the_next.
"""


# Was: result = transform(source)
# Now: if fallback:
# Now: result = transform(source)
def restore(source, field, fallback, high, adjustment):
    if fallback:
        result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result
