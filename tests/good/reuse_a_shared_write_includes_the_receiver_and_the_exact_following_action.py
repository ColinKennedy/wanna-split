"""A shared write includes the receiver and the exact following action.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``restore`` in
bad/reuse_repeated_updates_take_different_owners_and_finish_each_before_the_next.
"""


# Was: notify.changed(source)
# Was: notify.changed(result)
# Now: notify.pop(source)
# Now: notify.pop(result)
def restore(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.pop(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.pop(result)
    return result


# Was: notify.changed(result)
# Now: notify.changed(source)
def restore_2(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(source)
    return result


# Was: notify.changed(result)
# Now: notify.saved(result)
def restore_3(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.saved(result)
    return result


# Was: notify.changed(result)
# Now: notify.changed(result, field)
def restore_4(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result, field)
    return result


# Was: for _, _, row in result.records(active=True):
# Now: for _, _, row in result.records(active=False):
def restore_5(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=False):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Was: row[field] = high - (row.get(field, fallback) - adjustment)
# Now: row[field] = high - (row.get(field, 0) - adjustment)
def restore_6(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, 0) - adjustment)
    notify.changed(result)
    return result


# Was: row[field] = high - (row.get(field, fallback) - adjustment)
# Now: row['other'] = high - (row.get(field, fallback) - adjustment)
def restore_7(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row['other'] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Was: return result
# Now: return row
def restore_8(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return row


# Now: trace(entry)
def restore_9(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    trace(entry)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Was: result = transform(source)
# Now: if fallback:
# Now: result = transform(source)
def restore_10(source, field, fallback, high, adjustment):
    if fallback:
        result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result


# Was: entry[field] = high - (entry.get(field, fallback) - adjustment)
# Was: row[field] = high - (row.get(field, fallback) - adjustment)
# Now: entry[field] = high - (entry.get(field, fallback) - adjustment.pop())
# Now: row[field] = high - (row.get(field, fallback) - adjustment.pop())
def restore_11(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment.pop())
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment.pop())
    notify.changed(result)
    return result


def restore_12(source, field, fallback, high, adjustment):
    source = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in source.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(source)
    return source
