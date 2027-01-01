"""A pair repacked after one direct conversion still needs a real caller.

A useful helper leaves another meaningful step in its caller.
"""


def table(entries):
    missing = []
    loaded = []
    seen = set()
    for entry in entries:
        if not valid(entry):
            missing.append(entry)
            continue
        detail = fetch(entry)
        if detail.id in seen:
            continue
        seen.add(detail.id)
        loaded.append(detail)
    rows = format_rows(loaded)
    return Table(rows=rows, missing=missing)
