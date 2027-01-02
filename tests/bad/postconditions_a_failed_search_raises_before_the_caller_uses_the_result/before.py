"""A failed search raises before the caller uses the result.

A required result of a scan can own its failure path.
"""


def assign(tasks, rooms):
    for task in tasks:
        match = None
        for room in rooms:
            free = available(room)
            if free and free.size >= task.size:
                match = free.code
                break
        if not match:
            raise Unavailable(task)
        book(task, match)
