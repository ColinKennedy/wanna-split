"""Both layouts and the exact index must agree.

Each pass keeps its position, iteration order and updates to shared data.

``Was`` compares with ``merge`` in
bad/passes_publish_the_list_before_populating_it_then_rewrite_the_aligned_rows.
"""


# Was: entry = Column()
# Now: entry = Header()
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
            entry = Header()
            entry.key = key
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Was: entry.data = convert(lookup)
# Now: entry.extra = convert(lookup)
def merge_2(grid, source, config):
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
            entry.extra = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Was: entry.key = key
# Now: entry.key = i
def merge_3(grid, source, config):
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
            entry.key = i
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Was: grid.width = len(grid.columns)
# Now: grid.width = len(grid.other)
def merge_4(grid, source, config):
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


# Was: row[j] = entry
# Now: row[i] = entry
def merge_5(grid, source, config):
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
            entry.data = convert(lookup)
            row[i] = entry
    del grid.previous
    combine(grid.columns, rows)


# Was: if row[j] is None:
# Was: lookup = row[j]
# Now: if other[j] is None:
# Now: lookup = other[j]
def merge_6(grid, source, config):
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
            if other[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = other[j]
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Now: row = scratch
def merge_7(grid, source, config):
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
            row = scratch
            entry.key = key
            if row[j] is None:
                lookup = config.find(i, grid.previous, key)
            else:
                lookup = row[j]
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Was: column.key = key
# Now: column.key = (saved := key)
def merge_8(grid, source, config):
    keys, rows = align([entry.code for entry in source])
    grid.columns = slots = []
    for key in keys:
        column = Column()
        column.key = (saved := key)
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
            entry.data = convert(lookup)
            row[j] = entry
    del grid.previous
    combine(grid.columns, rows)


# Now: send(entry)
def merge_9(grid, source, config):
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
            entry.data = convert(lookup)
            row[j] = entry
    send(entry)
    del grid.previous
    combine(grid.columns, rows)
