"""Include every matching site without moving intervening work.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``restore`` in
bad/reuse_repeated_updates_take_different_owners_and_finish_each_before_the_next.
"""


# Now: for _, _, r in source.records(active=True):
# Now: r[field] = high - (r.get(field, fallback) - adjustment)
# Now: notify.changed(source)
def restore(source, field, fallback, high, adjustment):
    for _, _, r in source.records(active=True):
        r[field] = high - (r.get(field, fallback) - adjustment)
    notify.changed(source)
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Now: for _, _, r in source.records(active=True):
# Now: r[field] = high - (r.get(field, fallback) + adjustment)
# Now: notify.changed(source)
def restore_2(source, field, fallback, high, adjustment):
    for _, _, r in source.records(active=True):
        r[field] = high - (r.get(field, fallback) + adjustment)
    notify.changed(source)
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Now: for r in source.records(active=True):
# Now: r[field] = high - (r.get(field, fallback) - adjustment)
# Now: notify.changed(source)
def restore_3(source, field, fallback, high, adjustment):
    for r in source.records(active=True):
        r[field] = high - (r.get(field, fallback) - adjustment)
    notify.changed(source)
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result
