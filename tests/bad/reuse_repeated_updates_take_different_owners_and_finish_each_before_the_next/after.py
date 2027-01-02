"""Repeated updates take different owners and finish each before the next.

The same terminal computation can be named once and called in two places.
"""


def restore(source, field, fallback, high, adjustment):
    result = transform(source)
    _lines_9_11(source, adjustment, fallback, field, high)
    _lines_12_14(result, adjustment, fallback, field, high)
    return result


# WS210, changes source
def _lines_9_11(source, adjustment, fallback, field, high):
    for _, _, entry in source.records(active=True):
        entry[field] = high - (entry.get(field, fallback) - adjustment)
    notify.changed(source)


# WS210, changes result
def _lines_12_14(result, adjustment, fallback, field, high):
    for _, _, row in result.records(active=True):
        row[field] = high - (row.get(field, fallback) - adjustment)
    notify.changed(result)
