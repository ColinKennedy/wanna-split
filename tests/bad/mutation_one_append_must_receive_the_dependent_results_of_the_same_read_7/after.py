"""One append must receive the dependent results of the same read.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``read`` in
bad/mutation_keep_a_sentinel_loop_after_publication_and_before_the_final_read.
"""


# Was: cell = reader.parse(table, column)
# Now: cell = reader.parse(table, column, key=reader.keys.pop())
def read(reader, registry):
    table = _lines_14_18(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column, key=reader.keys.pop())
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_14_18(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table
