"""Preserve the callers policies and reject unrelated failure work.

A required result of a scan can own its failure path.

``Was`` compares with ``assign`` in
bad/postconditions_a_failed_search_raises_before_the_caller_uses_the_result.
"""


# Was: raise Unavailable(task)
# Now: raise Unavailable(rooms.pop())
def assign(tasks, rooms):
    for task in tasks:
        match = _lines_14_19(rooms, task)
        if not match:
            raise Unavailable(rooms.pop())
        book(task, match)


# WS201
def _lines_14_19(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match
