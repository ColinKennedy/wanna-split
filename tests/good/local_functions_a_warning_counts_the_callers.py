"""A warning counts the callers.

With ``stacklevel``, a warning could blame the wrong line after the move.
"""


def collect(rows, mode, limit):
    results = []
    send = results.append
    def save(row):
        warn("old", stacklevel=2)
        send(decorate(row, mode, limit))
    for row in rows:
        if row.is_visible:
            save(row)
    report(len(results))
    if limit:
        results = results[:limit]
    return results
