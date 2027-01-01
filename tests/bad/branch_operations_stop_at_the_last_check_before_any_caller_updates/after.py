"""Stop at the last check before any caller updates.

Leave selection in the caller, including enclosing loops and handlers.
"""


def group(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = _lines_12_17(index, key)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# WS201
def _lines_12_17(index, key):
    members = [key] + list(index[key])
    for key in members:
        for peer in members:
            if key != peer and peer not in index[key]:
                message = "missing pair"
                raise ValueError(message)
    return members


# Was: message = "missing pair"
# Was: raise ValueError(message)
# Now: raise ValueError(key, peer)
def group_2(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = _lines_32_36(index, key)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# WS201
def _lines_32_36(index, key):
    members = [key] + list(index[key])
    for key in members:
        for peer in members:
            if key != peer and peer not in index[key]:
                raise ValueError(key, peer)
    return members
