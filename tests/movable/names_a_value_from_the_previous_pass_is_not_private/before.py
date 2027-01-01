"""A value from the previous pass is not private.

Tell values that stay inside a range from names that the caller still needs.
"""


def scan(rows):
    last = None
    for row in rows:
        same = row == last  # split
        last = clean(row)  # split
        report(same, last)
    return rows
