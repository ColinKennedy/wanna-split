"""Move all setup and return both method calls.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``dispatch`` in
bad/branch_operations_move_all_setup_and_return_both_method_calls.
"""


# Now: finally:
# Now: cleanup()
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
            return engine.pool.submit(task.data, route=route, mode=mode)
        finally:
            cleanup()
    return engine.idle()
