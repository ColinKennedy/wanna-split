"""The record must still depend on the aligned row.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``merge`` in
bad/passes_publish_the_list_before_populating_it_then_rewrite_the_aligned_rows.
"""


# Now: lookup = cached
def merge(grid, source, config):
    keys, rows = align([entry.code for entry in source])
    grid.columns = slots = []
    for key in keys:
        column = Column()
        column.key = key
        column.data = config.default or None
        slots.append(column)
    grid.width = len(grid.columns)

    for i, row in enumerate(rows):
        for j, key in enumerate(keys):
            entry = Column()
            entry.key = key
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
                lookup = cached
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)
