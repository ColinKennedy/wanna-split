"""Stop at the last check before any caller updates.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``group`` in
bad/branch_operations_stop_at_the_last_check_before_any_caller_updates.
"""


# Was: message = "missing pair"
# Was: raise ValueError(message)
# Now: raise ValueError(key, peer)
def group(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = _lines_18_22(index, key)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# WS201
def _lines_18_22(index, key):
    members = [key] + list(index[key])
    for key in members:
        for peer in members:
            if key != peer and peer not in index[key]:
                raise ValueError(key, peer)
    return members
