"""An effect in the else clause does not make the loop body useful.

Check the boundary between preparing records and dispatching batches.

``Was`` compares with ``inspect`` in
good/delivery_discarded_local_calculations_are_not_a_delivery_step.py.
"""


# Now: else:
# Now: done()
def inspect(records, width):
    for offset in range(0, len(records), width):
        group = records[offset : offset + width]
    else:
        done()
    return len(records)
