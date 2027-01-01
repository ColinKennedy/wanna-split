"""Move all setup and return both method calls.

Leave selection in the caller, including enclosing loops and handlers.
"""


def dispatch(engine, task):
    if task is not None:
        return _lines_9_21(engine, task)
    return engine.idle()


# WS205, changes task
def _lines_9_21(engine, task):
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
