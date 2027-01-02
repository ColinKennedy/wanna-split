"""Renaming locals does not move boundaries.

Check the split planner without calling a model.
"""


def shipping_quote(order, carrier):
    rate = _lines_8_15(carrier, order)

    kg = _lines_17_24(carrier, order)

    cost = rate * kg
    return max(cost, carrier["minimum"])


# WS201
def _lines_8_11(order):
    destination = order["destination"]
    d = destination["postal_code"]
    normalized_uppercase_postal_code = d.replace(" ", "").upper()
    prefix = normalized_uppercase_postal_code[:3]
    return prefix


# WS201
def _lines_8_13(carrier, order):
    prefix = _lines_8_11(order)
    zones = carrier["zones"]
    zone = zones.get(prefix, "remote")
    return zone


# WS201
def _lines_8_15(carrier, order):
    zone = _lines_8_13(carrier, order)
    rates = carrier["rates"]
    rate = rates[zone]
    return rate


# WS201
def _lines_17_21(order):
    grams = 0
    for item in order["items"]:
        quantity = item["quantity"]
        unit_weight = item["grams"]
        grams += quantity * unit_weight
    return grams


# WS201
def _lines_17_24(carrier, order):
    grams = _lines_17_21(order)
    packaging = carrier["packaging_grams"]
    packed = grams + packaging
    kg = (packed + 999) // 1000
    return kg
