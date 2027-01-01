"""Preserve the callers policies and reject unrelated failure work.

A required result of a scan can own its failure path.

``Was`` compares with ``assign`` in
bad/postconditions_a_failed_search_raises_before_the_caller_uses_the_result.
"""


# Was: if not match:
# Now: if not match and task.urgent:
def assign(tasks, rooms):
    for task in tasks:
        match = _lines_14_19(rooms, task)
        if not match and task.urgent:
            raise Unavailable(task)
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


# Was: if not match:
# Now: if not task:
def assign_2(tasks, rooms):
    for task in tasks:
        match = _lines_29_34(rooms, task)
        if not task:
            raise Unavailable(task)
        book(task, match)


# WS201
def _lines_29_34(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match


# Was: raise Unavailable(task)
# Now: continue
def assign_3(tasks, rooms):
    for task in tasks:
        match = _lines_44_49(rooms, task)
        if not match:
            continue
        book(task, match)


# WS201
def _lines_44_49(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match


# Now: log(task)
def assign_4(tasks, rooms):
    for task in tasks:
        match = _lines_58_63(rooms, task)
        if not match:
            log(task)
            raise Unavailable(task)
        book(task, match)


# WS201
def _lines_58_63(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match


# Was: raise Unavailable(task)
# Now: raise Unavailable(rooms.pop())
def assign_5(tasks, rooms):
    for task in tasks:
        match = _lines_74_79(rooms, task)
        if not match:
            raise Unavailable(rooms.pop())
        book(task, match)


# WS201
def _lines_74_79(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match


# Was: def assign(tasks, rooms):
# Was: raise Unavailable(task)
# Now: def assign(tasks, rooms, policy):
# Now: raise Unavailable(policy)
def assign_6(tasks, rooms, policy):
    for task in tasks:
        match = _lines_91_96(rooms, task)
        if not match:
            raise Unavailable(policy)
        book(task, match)


# WS201
def _lines_91_96(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match


# Now: else:
# Now: log(match)
def assign_7(tasks, rooms):
    for task in tasks:
        match = _lines_106_111(rooms, task)
        if not match:
            raise Unavailable(task)
        else:
            log(match)
        book(task, match)


# WS201
def _lines_106_111(rooms, task):
    match = None
    for room in rooms:
        free = available(room)
        if free and free.size >= task.size:
            match = free.code
            break
    return match
