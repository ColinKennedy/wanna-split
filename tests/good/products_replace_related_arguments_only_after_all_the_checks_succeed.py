"""Replace related arguments only after all the checks succeed.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``parcels`` in
bad/products_replace_related_arguments_only_after_all_the_checks_succeed.
"""


# Was: guest = {guest} if guest in stock else guest
# Now: guest = {vip} if guest in stock else guest
def parcels(stock, vip, guest, team):
    try:
        vip = {vip} if vip in stock else vip
        guest = {vip} if guest in stock else guest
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


# Was: guest = {guest} if guest in stock else guest
# Now: guest = {guest} if guest in team else guest
def parcels_2(stock, vip, guest, team):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in team else guest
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


# Was: overlap = vip & guest & team
# Now: overlap = vip & guest
def parcels_3(stock, vip, guest, team):
    try:
        vip = {vip} if vip in stock else vip
        guest = {guest} if guest in stock else guest
        team = {team} if team in stock else team
        overlap = vip & guest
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


# Was: raise Invalid()
# Now: pass
def parcels_4(stock, vip, guest, team):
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
        pass
    if not available(stock):
        raise Closed()
    for entry in stock:
        allocate(entry, vip, guest, team)


# Was: if not available(stock):
# Now: if not available(stock.pop()):
def parcels_5(stock, vip, guest, team):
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
    if not available(stock.pop()):
        raise Closed()
    for entry in stock:
        allocate(entry, vip, guest, team)


# Was: if not available(stock):
# Now: if not available(vip):
def parcels_6(stock, vip, guest, team):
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
    if not available(vip):
        raise Closed()
    for entry in stock:
        allocate(entry, vip, guest, team)
