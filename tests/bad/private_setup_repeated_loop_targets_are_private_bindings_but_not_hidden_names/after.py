"""Repeated loop targets are private bindings but not hidden names.

The caller can forget how a local collection or prepared call was built.
"""


def classify(rows, options, more):
    removed = _lines_8_16(options, rows)
    expire(removed)
    for row, group in more:
        for tag in group:
            for key in options:
                report(row, key, tag)


# WS201
def _lines_8_16(options, rows):
    removed = set()
    for row, group in rows:
        found = False
        for tag in group:
            for key in options:
                if tag.matches(key):
                    found = True
        if not found:
            removed.add(row.name)
    return removed
