"""A fourth parameter must only be called and receive the loops work.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, width, queue, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        publish_batch(queue, emit(group))
    return len(records)
