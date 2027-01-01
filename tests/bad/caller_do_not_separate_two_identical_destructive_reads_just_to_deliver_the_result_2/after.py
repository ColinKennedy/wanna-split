"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``consume`` in
good/caller_do_not_separate_two_identical_destructive_reads_just_to_deliver_the_result_6.py.
"""


# Was: data = reader.queue.pop()
# Now: data = reader.queue.pop(0)
def consume(reader):
    data = reader.queue.pop(0)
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
