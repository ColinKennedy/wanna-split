"""One append must receive the dependent results of the same read.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``read`` in
bad/mutation_keep_a_sentinel_loop_after_publication_and_before_the_final_read.
"""


# Was: cell = reader.parse(table, column)
# Now: cell = reader.parse(table, None)
def read(reader, registry):
    table = _lines_14_18(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, None)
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


# Was: cell = reader.parse(table, column)
# Now: cell = reader.parse(registry, column)
def read_2(reader, registry):
    table = _lines_36_40(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(registry, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_36_40(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: cell = reader.parse(table, column)
# Now: cell = reader.parse(table, transform(column))
def read_3(reader, registry):
    table = _lines_58_62(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, transform(column))
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_58_62(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: while not reader.done(Stop):
# Now: while not foreign.done(Stop):
def read_4(reader, registry):
    table = _lines_80_84(reader)
    registry.append(table)
    while not foreign.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_80_84(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: while not reader.done(Stop):
# Now: while not reader.done(reader.flags.popleft()):
def read_5(reader, registry):
    table = _lines_102_106(reader)
    registry.append(table)
    while not reader.done(reader.flags.popleft()):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_102_106(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: column = reader.parse(table, None)
# Now: column = reader.parse(table, reader.defaults.pop())
def read_6(reader, registry):
    table = _lines_124_128(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, reader.defaults.pop())
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_124_128(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: cell = reader.parse(table, column)
# Now: cell = reader.parse(table, column, key=reader.keys.pop())
def read_7(reader, registry):
    table = _lines_146_150(reader)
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
def _lines_146_150(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: cell = reader.parse(table, column)
# Now: cell = other.parse(table, column)
def read_8(reader, registry):
    table = _lines_168_172(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = other.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_168_172(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: table.entries.append((column, cell))
# Now: table.entries.append((column, column))
def read_9(reader, registry):
    table = _lines_190_194(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, column))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_190_194(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: table.entries.append((column, cell))
# Now: registry.entries.append((column, cell))
def read_10(reader, registry):
    table = _lines_212_216(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        registry.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_212_216(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Now: publish(column)
def read_11(reader, registry):
    table = _lines_233_237(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        publish(column)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_233_237(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Now: else:
# Now: finalize()
def read_12(reader, registry):
    table = _lines_256_260(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    else:
        finalize()
    end = reader.next()
    table.end = end.offset
    return table


# WS201
def _lines_256_260(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table


# Was: return table
# Now: return table, cell
def read_13(reader, registry):
    table = _lines_280_284(reader)
    registry.append(table)
    while not reader.done(Stop):
        # old = reader.peek()
        column = reader.parse(table, None)
        # if duplicate(column, old):
        #     raise Conflict(old)
        cell = reader.parse(table, column)
        # table.entries[column] = cell
        table.entries.append((column, cell))
    end = reader.next()
    table.end = end.offset
    return table, cell


# WS201
def _lines_280_284(reader):
    header = reader.header()
    kind = header.kind
    if kind is None:
        kind = reader.detect(header)
    table = Table(kind, header.offset)
    return table
