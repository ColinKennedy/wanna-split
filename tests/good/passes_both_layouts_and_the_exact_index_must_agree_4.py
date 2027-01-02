"""Both layouts and the exact index must agree.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``merge`` in
bad/passes_publish_the_list_before_populating_it_then_rewrite_the_aligned_rows.
"""


# Was: grid.width = len(grid.columns)
# Now: grid.width = len(grid.other)
def merge(grid, source, config):
    keys, rows = align([entry.code for entry in source])
    grid.columns = slots = []
    for key in keys:
        column = Column()
        column.key = key
        column.data = config.default or None
        slots.append(column)
    grid.width = len(grid.other)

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
    del grid.previous
    combine(grid.columns, rows)
