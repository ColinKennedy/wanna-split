"""Later code calls it again.

The helper would have to give back the function.
"""


def collect(rows, mode, limit):
    results = []
    send = results.append
    def save(row):
        value = decorate(row, mode, limit)
        send(value)
    for row in rows:
        if row.is_visible:
            save(row)
    report(len(results))
    if limit:
        save(limit)
    return results
