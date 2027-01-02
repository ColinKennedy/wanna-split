"""Keeps both lookups in order even when the caller still needs the request.

Resolve one provisional value without hiding the caller's use of the request.
"""


def dispatch(destination, account, payload):
    route = _lines_8_17(account, destination)

    record(destination, route)
    return send(route, payload)


# WS201
def _lines_8_17(account, destination):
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
