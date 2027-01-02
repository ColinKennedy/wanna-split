"""Replace related arguments only after all the checks succeed.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``parcels`` in
bad/products_replace_related_arguments_only_after_all_the_checks_succeed.
"""


# Was: guest = {guest} if guest in stock else guest
# Now: guest = {guest} if guest in team else guest
def parcels(stock, vip, guest, team):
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
