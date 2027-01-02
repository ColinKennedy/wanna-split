"""The fallback guard and final conversion must resolve the same value.

Resolve one provisional value without hiding the caller's use of the request.

A diagnostic mentioning the route does not make this a route check.

``Was`` compares with ``dispatch`` in
bad/resolution_keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request.
"""


# Was: if not route:
# Was: raise ValueError(destination)
# Now: if not payload:
# Now: raise ValueError(route)
def dispatch(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not payload:
        raise ValueError(route)
    route = parse(route)

    record(destination, route)
    return send(route, payload)
