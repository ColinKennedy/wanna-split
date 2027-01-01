"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``consume`` in
good/caller_do_not_separate_two_identical_destructive_reads_just_to_deliver_the_result.py.
"""


# Was: data = reader.queue.pop()
# Now: data = reader.other.pop()
def consume(reader):
    data = reader.other.pop()
    result = _lines_14_19(data, reader)
    reader.send(result)


# WS201
def _lines_14_19(data, reader):
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result


# Was: data = reader.queue.pop()
# Now: data = reader.queue.pop(0)
def consume_2(reader):
    data = reader.queue.pop(0)
    result = _lines_27_32(data, reader)
    reader.send(result)


# WS201
def _lines_27_32(data, reader):
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result


# Was: data = reader.queue.pop()
# Was: kind = reader.queue.pop()
# Now: data = reader.queue.peek()
# Now: kind = reader.queue.peek()
def consume_3(reader):
    data = reader.queue.peek()
    result = _lines_42_47(data, reader)
    reader.send(result)


# WS201
def _lines_42_47(data, reader):
    kind = reader.queue.peek()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result


# Was: reader.send(result)
# Now: reader.send(result, now())
def consume_4(reader):
    result = _lines_54_60(reader)
    reader.send(result, now())


# WS201
def _lines_54_60(reader):
    data = reader.queue.pop()
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result


# Now: reader.prepare()
def consume_5(reader):
    reader.prepare()
    result = _lines_67_73(reader)
    reader.send(result)


# WS201
def _lines_67_73(reader):
    data = reader.queue.pop()
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result
