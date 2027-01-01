"""Move all setup and return both method calls.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``dispatch`` in
bad/branch_operations_move_all_setup_and_return_both_method_calls.
"""


# Was: return engine.pool.submit(task.data, route=route, mode=mode)
# Now: engine.pool.submit(task.data, route=route, mode=mode)
def dispatch(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            engine.pool.submit(task.data, route=route, mode=mode)
    return engine.idle()


# Was: except OldApi:
# Now: except:
def dispatch_2(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except:
            return engine.pool.submit(task.data, route=route, mode=mode)
    return engine.idle()


# Was: task.limits = limits
# Now: engine.limits = limits
def dispatch_3(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            engine.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(task.data, route=route, mode=mode)
    return engine.idle()


# Was: return engine.pool.submit(task.data, route=route, mode=mode)
# Now: return engine.pool.submit(engine.data, route=route, mode=mode)
def dispatch_4(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(engine.data, route=route, mode=mode)
    return engine.idle()


# Was: return engine.pool.submit(task.data, route=route, mode=mode)
# Now: return engine.pool.submit(task.data, route=mode, mode=mode)
def dispatch_5(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(task.data, route=mode, mode=mode)
    return engine.idle()


# Was: task.ready
# Now: send(task)
def dispatch_6(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        send(task)
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(task.data, route=route, mode=mode)
    return engine.idle()


# Now: finally:
# Now: cleanup()
def dispatch_7(engine, task):
    if task is not None:
        if (limits := engine.limits) is not None:
            task.limits = limits
        task.ready
        route = None
        mode = engine.default
        if engine.fast:
            mode = None
        elif engine.offline:
            route = engine.local
        try:
            return engine.pool.run(task, route=route, mode=mode)
        except OldApi:
            return engine.pool.submit(task.data, route=route, mode=mode)
        finally:
            cleanup()
    return engine.idle()
