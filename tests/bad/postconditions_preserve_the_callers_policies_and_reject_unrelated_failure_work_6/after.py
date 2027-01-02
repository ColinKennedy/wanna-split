"""Preserve the callers policies and reject unrelated failure work.

A required result of a scan can own its failure path.

``Was`` compares with ``assign`` in
bad/postconditions_a_failed_search_raises_before_the_caller_uses_the_result.
"""


# Was: def assign(tasks, rooms):
# Was: raise Unavailable(task)
# Now: def assign(tasks, rooms, policy):
# Now: raise Unavailable(policy)
def assign_6(tasks, rooms, policy):
    for task in tasks:
        match = _lines_16_21(rooms, task)
        if not match:
            raise Unavailable(policy)
        book(task, match)


# WS201
def _lines_16_21(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match
