"""The store must be a complete and independent last step.

A helper may compute the replacement while the caller owns the indexed store.

``Was`` compares with ``update_rows`` in
bad/indexed_assignment_final_expression_moves_but_the_indexed_store_stays_in_the_loop.
"""


# Was: space = width - used
# Now: space = width - used - position
def update_rows(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used - position
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: table[choose(position)] = formatter("").join(rendered)
def update_rows_2(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[choose(position)] = formatter("").join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: table[other] = formatter("").join(rendered)
def update_rows_3(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[other] = formatter("").join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: table.other = formatter("").join(rendered)
def update_rows_4(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table.other = formatter("").join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: rendered[position] = formatter("").join(rendered)
def update_rows_5(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        rendered[position] = formatter("").join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: table[position] = palette[width].join(rendered)
def update_rows_6(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = palette[width].join(rendered)


# Was: def update_rows(table, width, palette, formatter):
# Was: table[position] = formatter("").join(rendered)
# Now: def update_rows(table, width, palette, formatter, row_factory):
# Now: table[position] = row_factory.join(rendered)
def update_rows_7(table, width, palette, formatter, row_factory):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = row_factory.join(rendered)


# Was: table[position] = formatter("").join(rendered)
# Now: table[position] = formatter("").join(rendered, position)
def update_rows_8(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered, position)


# Was: table[position] = formatter("").join(rendered)
# Now: table[position] = formatter("").join(result := rendered)
def update_rows_9(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(result := rendered)


# Now: remember(rendered)
def update_rows_10(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)
        remember(rendered)


# Now: return rendered
def update_rows_11(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)
    return rendered


# Now: sum = defer
def update_rows_12(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(piece.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)
    sum = defer


# Was: used = sum(measure(piece.size) for piece in pieces)
# Now: used = sum(measure(row.size) for piece in pieces)
def update_rows_13(table, width, palette, formatter):
    for position, row in enumerate(table):
        if not row:
            continue
        pieces = row.split()
        used = sum(measure(row.size) for piece in pieces)
        space = width - used
        rendered = []
        for part in pieces:
            fragment = paint(palette, part, space)
            rendered.append(formatter(fragment))
        table[position] = formatter("").join(rendered)
