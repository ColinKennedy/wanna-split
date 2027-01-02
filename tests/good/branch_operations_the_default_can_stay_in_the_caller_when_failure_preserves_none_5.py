"""The default can stay in the caller when failure preserves none.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``measure`` in
bad/branch_operations_the_default_can_stay_in_the_caller_when_failure_preserves_none.
"""


# Was: source = source.unpack()
# Now: for amount in source.records:
# Now: pass
def measure(source):
    amount = None
    if source.compressed:
        for amount in source.records:
            pass
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)
