"""Renaming locals does not move boundaries.

Check the split planner without calling a model.
"""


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
    return max(cost, carrier["minimum"])


def shipping_quote_2(order, carrier):
    destination = order["destination"]
    d = destination["postal_code"]
    normalized_uppercase_postal_code = d.replace(" ", "").upper()
    prefix = normalized_uppercase_postal_code[:3]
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
    kg = (packed + 999) // 1000

    cost = rate * kg
    return max(cost, carrier["minimum"])
