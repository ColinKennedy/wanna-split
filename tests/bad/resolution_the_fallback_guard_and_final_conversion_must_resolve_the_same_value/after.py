"""The fallback guard and final conversion must resolve the same value.

Resolve one provisional value without hiding the caller's use of the request.

A diagnostic mentioning the route does not make this a route check.

``Was`` compares with ``dispatch`` in
bad/resolution_keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request.
"""


# Was: pass
# Now: raise
def dispatch(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    route = _lines_18_23(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)


# WS202
def _lines_18_23(destination):
    try:
        route = destination.address()
    except AttributeError:
        raise
    if not route:
        raise ValueError(destination)
    return route
