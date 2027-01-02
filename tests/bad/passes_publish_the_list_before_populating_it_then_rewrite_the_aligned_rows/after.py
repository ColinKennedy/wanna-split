"""Publish the list before populating it then rewrite the aligned rows.

Each pass keeps its position, iteration order and updates to shared data.
"""


def merge(grid, source, config):
    keys, rows = align([entry.code for entry in source])
    grid.columns = slots = []
    _lines_10_14(config, keys, slots)
    grid.width = len(grid.columns)

    _lines_17_26(config, grid, keys, rows)
    del grid.previous
    combine(grid.columns, rows)


# WS209
def _lines_10_14(config, keys, slots):
    for key in keys:
        column = Column()
        column.key = key
        column.data = config.default or None
        slots.append(column)


# WS209, changes rows
def _lines_17_26(config, grid, keys, rows):
    for i, row in enumerate(rows):
        for j, key in enumerate(keys):
            entry = Column()
            entry.key = key
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
            entry.data = convert(lookup)
            row[j] = entry
