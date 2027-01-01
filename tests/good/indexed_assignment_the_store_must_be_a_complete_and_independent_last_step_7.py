"""The store must be a complete and independent last step.

A helper may compute the replacement while the caller owns the indexed store.

``Was`` compares with ``update_rows`` in
bad/indexed_assignment_final_expression_moves_but_the_indexed_store_stays_in_the_loop.
"""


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
