"""Stop at the last check before any caller updates.

Leave selection in the caller, including enclosing loops and handlers.
"""


def group(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: message = "missing pair"
# Was: raise ValueError(message)
# Now: raise ValueError(key, peer)
def group_2(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        raise ValueError(key, peer)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result
