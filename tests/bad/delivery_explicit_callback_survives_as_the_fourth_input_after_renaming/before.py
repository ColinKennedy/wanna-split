"""Explicit callback survives as the fourth input after renaming.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, width, queue, emit):
    if not records:
        return 0
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        emit(queue, group)
    return len(records)
