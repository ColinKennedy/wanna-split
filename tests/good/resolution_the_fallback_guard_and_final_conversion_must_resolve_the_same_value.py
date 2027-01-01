"""The fallback guard and final conversion must resolve the same value.

Resolve one provisional value without hiding the caller's use of the request.

A diagnostic mentioning the route does not make this a route check.

``Was`` compares with ``dispatch`` in
bad/resolution_keeps_both_lookups_in_order_even_when_the_caller_still_needs_the_request.
"""


def dispatch(destination, account, payload):
    route = destination
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)


# Was: if not route:
# Was: raise ValueError(destination)
# Now: if not payload:
# Now: raise ValueError(route)
def dispatch_2(destination, account, payload):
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


# Was: route = parse(route)
# Now: route = parse(destination)
def dispatch_3(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse(destination)

    record(destination, route)
    return send(route, payload)


# Was: if not destination:
# Now: if not payload:
def dispatch_4(destination, account, payload):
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


# Was: route = parse(route)
# Now: route = parse((route := payload))
def dispatch_5(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    if not route:
        raise ValueError(destination)
    route = parse((route := payload))

    record(destination, route)
    return send(route, payload)


# Was: if not route:
# Was: raise ValueError(destination)
def dispatch_6(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    route = parse(route)

    record(destination, route)
    return send(route, payload)


# Now: publish(payload)
def dispatch_7(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        pass
    publish(payload)
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)


# Was: pass
# Now: account.reset()
def dispatch_8(destination, account, payload):
    route = destination
    if not destination:
        route = account.default_route()
    try:
        route = destination.address()
    except AttributeError:
        account.reset()
    if not route:
        raise ValueError(destination)
    route = parse(route)

    record(destination, route)
    return send(route, payload)
