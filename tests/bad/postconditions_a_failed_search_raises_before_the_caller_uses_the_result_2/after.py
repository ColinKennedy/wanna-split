"""A failed search raises before the caller uses the result.

A required result of a scan can own its failure path.

``Was`` compares with ``assign`` in
bad/postconditions_a_failed_search_raises_before_the_caller_uses_the_result.
"""


# Was: if not match:
# Now: if match is None:
def assign(tasks, rooms):
    for task in tasks:
        match = _lines_14_21(rooms, task)
        book(task, match)


# WS201
def _lines_14_21(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    if match is None:
        raise Unavailable(task)
    return match
