"""Replace related arguments only after all the checks succeed.

Related products earn a shared boundary through their data dependencies.
"""


def parcels(stock, vip, guest):
    vip, guest = _lines_8_20(guest, stock, vip)
    for entry in stock:
        allocate(entry, vip, guest)


# WS213
def _lines_8_20(guest, stock, vip):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in stock else guest
        overlap = vip & guest
        if overlap:
            raise Conflict(overlap)
        combined = vip | guest
        if combined - stock:
            raise Missing(combined)
    except TypeError:
        raise Invalid()
    if not available(stock):
        raise Closed()
    return (vip, guest)
