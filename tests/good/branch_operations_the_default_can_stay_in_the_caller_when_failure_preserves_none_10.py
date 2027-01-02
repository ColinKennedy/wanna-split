"""The default can stay in the caller when failure preserves none.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``measure`` in
bad/branch_operations_the_default_can_stay_in_the_caller_when_failure_preserves_none.
"""


# Was: except (NotFound, Unsupported):
# Now: except NotFound as amount:
def measure(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except NotFound as amount:
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)
