"""Dynamic scope blocks extraction and a returned generator does not.

Check the split planner without calling a model.

``Was`` compares with ``shipping_quote`` in
bad/planning_renaming_locals_does_not_move_boundaries.
"""


# Was: return max(cost, carrier["minimum"])
# Now: return (rate for _ in items)
def shipping_quote(order, carrier):
    rate = _lines_13_20(carrier, order)

    kilograms = _lines_22_29(carrier, order)

    cost = rate * kilograms
    return (rate for _ in items)


# WS201
def _lines_13_15(order):
    destination = order["destination"]
    raw_code = destination["postal_code"]
    compact = raw_code.replace(" ", "").upper()
    return compact


# WS201
def _lines_13_20(carrier, order):
    compact = _lines_13_15(order)
    prefix = compact[:3]
    zones = carrier["zones"]
    zone = zones.get(prefix, "remote")
    rates = carrier["rates"]
    rate = rates[zone]
    return rate


# WS201
def _lines_22_26(order):
    grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_weight = item["grams"]
        grams += quantity * unit_weight
    return grams


# WS201
def _lines_22_29(carrier, order):
    grams = _lines_22_26(order)
    packaging = carrier["packaging_grams"]
    packed = grams + packaging
    kilograms = (packed + 999) // 1000
    return kilograms
