"""Stop at the last check before any caller updates.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``group`` in
bad/branch_operations_stop_at_the_last_check_before_any_caller_updates.
"""


# Was: result.append(tuple(members))
# Now: result.append((key, members))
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
            result.append((key, members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: result.append(tuple(members))
# Now: result.append((peer, members))
def group_2(index, pending):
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
            result.append((peer, members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: for peer in members:
# Now: for peer in index:
def group_3(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in index:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: if key != peer and peer not in index[key]:
# Now: if key not in index:
def group_4(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key not in index:
                        message = "missing pair"
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: raise ValueError(message)
# Now: return message
def group_5(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        return message
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# Now: index.remove(peer)
def group_6(index, pending):
    result = []
    while pending:
        key = pending.pop()
        if key in index:
            members = [key] + list(index[key])
            for key in members:
                for peer in members:
                    if key != peer and peer not in index[key]:
                        message = "missing pair"
                        index.remove(peer)
                        raise ValueError(message)
            result.append(tuple(members))
            index.consume(members)
            pending.extend(members)
    return result


# Was: members = [key] + list(index[key])
# Now: audit(); members = [key] + list(index[key])
def group_7(index, pending):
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
