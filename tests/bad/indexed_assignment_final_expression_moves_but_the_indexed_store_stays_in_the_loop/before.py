"""Final expression moves but the indexed store stays in the loop.

A helper may compute the replacement while the caller owns the indexed store.
"""


def update_rows(table, width, palette, formatter):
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
