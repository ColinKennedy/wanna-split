"""Keep a sentinel loop after publication and before the final read.

Mutations belong to one operation only when its inputs and effects stay
visible.
"""


def read(reader, registry):
    table = _lines_9_13(reader)
    registry.append(table)
    _lines_15_22(reader, table)
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_9_13(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# WS209, changes table
def _lines_15_22(reader, table):
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
