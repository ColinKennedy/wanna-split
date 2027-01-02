"""Repeated updates take different owners and finish each before the next.

The same terminal computation can be named once and called in two places.
"""


def restore(source, field, fallback, high, adjustment):
    result = transform(source)
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
    return result
