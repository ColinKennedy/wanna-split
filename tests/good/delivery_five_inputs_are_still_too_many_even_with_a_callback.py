"""Five inputs are still too many even with a callback.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, width, queue, options, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        emit(queue, group, options)
    return len(records)
