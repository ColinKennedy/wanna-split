"""Do not separate two identical destructive reads just to deliver the result.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``consume`` in
good/caller_do_not_separate_two_identical_destructive_reads_just_to_deliver_the_result_6.py.
"""


# Was: data = reader.queue.pop()
# Was: kind = reader.queue.pop()
# Now: data = reader.queue.popleft()
# Now: kind = reader.queue.popleft()
def consume(reader):
    data = reader.queue.popleft()
    kind = reader.queue.popleft()
    if kind == TEXT and not data:
        default = blank()
        result = decode(kind, default)
    else:
        result = decode(kind, data)
    reader.send(result)
