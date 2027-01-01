"""A loop calls its own function.

Nothing after the loop needs the function, so both move together.
"""


def collect(rows, mode, limit):
    results = _lines_8_15(limit, mode, rows)
    report(len(results))
    if limit:
        results = results[:limit]
    return results


# WS212
def _lines_8_15(limit, mode, rows):
    results = []
    send = results.append
    def save(row):
        value = decorate(row, mode, limit)
        send(value)
    for row in rows:
        if row.is_visible:
            save(row)
    return results
