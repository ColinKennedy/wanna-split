"""A failed search raises before the caller uses the result.

A required result of a scan can own its failure path.
"""


def assign(tasks, rooms):
    for task in tasks:
        match = _lines_9_16(rooms, task)
        book(task, match)


# WS201
def _lines_9_16(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    if not match:
        raise Unavailable(task)
    return match


# Was: if not match:
# Now: if match is None:
def assign_2(tasks, rooms):
    for task in tasks:
        match = _lines_24_31(rooms, task)
        book(task, match)


# WS201
def _lines_24_31(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    if match is None:
        raise Unavailable(task)
    return match
