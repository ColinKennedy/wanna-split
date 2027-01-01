"""Resolution does not own an independent result or leave only a return.

Resolve one provisional value without hiding the caller's use of the request.

``Was`` compares with ``dispatch`` in
bad/resolution_keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request.
"""


# Was: record(destination, route)
# Now: token = account.token()
# Now: record(token, route)
def dispatch(destination, account, payload):
    route = destination
    token = account.token()
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(token, route)
    return send(route, payload)


# Was: record(destination, route)
# Was: return send(route, payload)
# Now: return route
def dispatch_2(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse(route)

    return route
