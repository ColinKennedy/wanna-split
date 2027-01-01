"""Discarded local calculations are not a delivery step.

Check the boundary between preparing records and dispatching batches.
"""


def inspect(records, width):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
    return len(records)
