"""A shared write includes the receiver and the exact following action.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``restore`` in
bad/reuse_repeated_updates_take_different_owners_and_finish_each_before_the_next.
"""


# Was: entry[field] = high - (entry.get(field, fallback) - adjustment)
# Was: row[field] = high - (row.get(field, fallback) - adjustment)
# Now: entry[field] = high - (entry.get(field, fallback) - adjustment.pop())
# Now: row[field] = high - (row.get(field, fallback) - adjustment.pop())
def restore(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment.pop())
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment.pop())
    notify.changed(result)
    return result
