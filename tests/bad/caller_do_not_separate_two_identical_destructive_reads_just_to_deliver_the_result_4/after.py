"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``consume`` in
good/caller_do_not_separate_two_identical_destructive_reads_just_to_deliver_the_result_6.py.
"""


# Was: reader.send(result)
# Now: reader.send(result, now())
def consume(reader):
    result = _lines_13_19(reader)
    reader.send(result, now())


# WS201
def _lines_13_19(reader):
    data = reader.queue.pop()
    kind = reader.queue.pop()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    return result
