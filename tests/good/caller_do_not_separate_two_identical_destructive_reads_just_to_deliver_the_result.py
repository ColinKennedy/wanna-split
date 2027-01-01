"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.
"""


def consume(reader):
    data = reader.queue.pop()
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)


# Was: data = reader.queue.pop()
# Was: kind = reader.queue.pop()
# Now: data = reader.queue.popleft()
# Now: kind = reader.queue.popleft()
def consume_2(reader):
    data = reader.queue.popleft()
    kind = reader.queue.popleft()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)


# Was: data = reader.queue.pop()
# Was: kind = reader.queue.pop()
# Now: data = reader.queue.pop(0)
# Now: kind = reader.queue.pop(0)
def consume_3(reader):
    data = reader.queue.pop(0)
    kind = reader.queue.pop(0)
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)


def consume_4(reader):
    queue = reader.queue
    data = queue.pop()
    kind = queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)
