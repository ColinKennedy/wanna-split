"""A pair repacked after one direct conversion still needs a real caller.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``table`` in
good/caller_a_pair_repacked_after_one_direct_conversion_still_needs_a_real_caller_4.py.
"""


# Was: return Table(rows=rows, missing=missing)
# Now: return Table(rows=rows, missing=missing, total=len(entries))
def table(entries):
    missing, rows = _lines_13_25(entries)
    return Table(rows=rows, missing=missing, total=len(entries))


# WS213
def _lines_13_25(entries):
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
    return (missing, rows)
