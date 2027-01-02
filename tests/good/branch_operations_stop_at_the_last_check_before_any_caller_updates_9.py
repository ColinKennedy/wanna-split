"""Stop at the last check before any caller updates.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``group`` in
bad/branch_operations_stop_at_the_last_check_before_any_caller_updates.
"""


# Was: members = [key] + list(index[key])
# Now: audit(); members = [key] + list(index[key])
def group(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            audit(); members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result
