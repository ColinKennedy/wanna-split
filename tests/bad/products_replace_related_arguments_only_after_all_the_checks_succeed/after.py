"""Replace related arguments only after all the checks succeed.

Related products earn a shared boundary through their data dependencies.
"""


def parcels(stock, vip, guest, team):
    vip, guest, team = _lines_8_21(guest, stock, team, vip)
    for entry in stock:
        allocate(entry, vip, guest, team)


# WS213
def _lines_8_21(guest, stock, team, vip):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in stock else guest
        team = {team} if team in stock else team
        overlap = vip & guest & team
        if overlap:
            raise Conflict(overlap)
        combined = vip | guest | team
        if combined - stock:
            raise Missing(combined)
    except TypeError:
        raise Invalid()
    if not available(stock):
        raise Closed()
    return (vip, guest, team)


def parcels_2(stock, vip, guest):
    vip, guest = _lines_27_39(guest, stock, vip)
    for entry in stock:
        allocate(entry, vip, guest)


# WS213
def _lines_27_39(guest, stock, vip):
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
