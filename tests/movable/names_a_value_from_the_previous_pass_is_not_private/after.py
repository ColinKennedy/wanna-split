"""A value from the previous pass is not private.

Tell values that stay inside a range from names that the caller still needs.
"""


def scan(rows):
    last = None
    for row in rows:
        last, same = _lines_10_11(last, row)
        report(same, last)
    return rows


def _lines_10_11(last, row):
    same = row == last  # split
    last = clean(row)  # split
    return (last, same)
