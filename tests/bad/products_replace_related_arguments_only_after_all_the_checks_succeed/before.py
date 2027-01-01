"""Replace related arguments only after all the checks succeed.

Related products earn a shared boundary through their data dependencies.
"""


def parcels(stock, vip, guest, team):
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
    for entry in stock:
        allocate(entry, vip, guest, team)


def parcels_2(stock, vip, guest):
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
    for entry in stock:
        allocate(entry, vip, guest)
