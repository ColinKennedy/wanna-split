"""A pair repacked after one direct conversion still needs a real caller.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``table`` in
good/caller_a_pair_repacked_after_one_direct_conversion_still_needs_a_real_caller.py.
"""


# Was: rows = format_rows(loaded)
# Now: rows = format_rows(loaded, order=order())
def table(entries):
    loaded, missing = _lines_13_24(entries)
    rows = format_rows(loaded, order=order())
    return Table(rows=rows, missing=missing)


# WS213
def _lines_13_24(entries):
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
    return (loaded, missing)


# Was: rows = format_rows(loaded)
# Now: rows = format_rows(loaded) if show else []
def table_2(entries):
    loaded, missing = _lines_32_43(entries)
    rows = format_rows(loaded) if show else []
    return Table(rows=rows, missing=missing)


# WS213
def _lines_32_43(entries):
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
    return (loaded, missing)


# Was: return Table(rows=rows, missing=missing)
# Now: return Table(rows=rows, missing=missing, total=len(entries))
def table_3(entries):
    missing, rows = _lines_51_63(entries)
    return Table(rows=rows, missing=missing, total=len(entries))


# WS213
def _lines_51_63(entries):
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
