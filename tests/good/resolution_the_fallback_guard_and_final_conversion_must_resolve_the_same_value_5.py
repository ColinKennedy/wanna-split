"""The fallback guard and final conversion must resolve the same value.

Resolve one provisional value without hiding the caller's use of the request.

A diagnostic mentioning the route does not make this a route check.

``Was`` compares with ``dispatch`` in
bad/resolution_keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request.
"""


# Was: if not destination:
# Now: if not payload:
def dispatch(destination, account, payload):
    route = destination
    if not payload:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)
