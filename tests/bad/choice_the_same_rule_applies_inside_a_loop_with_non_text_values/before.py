"""The same rule applies inside a loop with non text values.

A branch can choose a private ingredient for a result the caller reuses.
"""


def place(grid, rows, scale):
    for row in rows:
        if row.inverted:
            offset = -1
        else:
            offset = 1
        position = offset * scale
        record(position)
        grid.add(row, position)
    return grid
