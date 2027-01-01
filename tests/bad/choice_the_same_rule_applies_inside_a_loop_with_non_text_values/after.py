"""The same rule applies inside a loop with non text values.

A branch can choose a private ingredient for a result the caller reuses.
"""


def place(grid, rows, scale):
    for row in rows:
        position = _lines_9_13(row, scale)
        record(position)
        grid.add(row, position)
    return grid


# WS201
def _lines_9_13(row, scale):
    if row.inverted:
        offset = -1
    else:
        offset = 1
    position = offset * scale
    return position
