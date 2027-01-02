"""Emitting does not excuse shared mutation.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, width, pending, emit):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
        pending.append(group)
        emit(group)
    return len(pending)
