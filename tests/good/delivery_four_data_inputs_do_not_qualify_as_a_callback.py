"""Four data inputs do not qualify as a callback.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, width, queue, options):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        publish_batch(queue, group, options)
    return len(records)
