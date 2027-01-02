"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.
"""


def consume(reader):
    queue = reader.queue
    data = queue.pop()
    kind = queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)
