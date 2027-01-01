"""A delayed rate read protects its binding but not the weight calculation.

Check the split planner without calling a model.

``Was`` compares with ``shipping_quote`` in
bad/planning_renaming_locals_does_not_move_boundaries.
"""


# Was: return max(cost, carrier["minimum"])
# Now: return lambda: rate
def shipping_quote(order, carrier):
    destination = order["destination"]
    raw_code = destination["postal_code"]
    compact = raw_code.replace(" ", "").upper()
    prefix = compact[:3]
    zones = carrier["zones"]
    zone = zones.get(prefix, "remote")
    rates = carrier["rates"]
    rate = rates[zone]

    grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_weight = item["grams"]
        grams += quantity * unit_weight
    packaging = carrier["packaging_grams"]
    packed = grams + packaging
    kilograms = (packed + 999) // 1000

    cost = rate * kilograms
    return lambda: rate
