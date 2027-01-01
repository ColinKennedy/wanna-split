"""A replacement object does not mutate the original receiver.

The caller retains every decision. A plan covers all corresponding bodies.
"""


def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        return _lines_12_22(compact, shipment)
    else:
        _lines_24_29(policy, shipment)
    return None


# WS205
def _lines_12_22(compact, shipment):
    route = shipment.route
    label = shipment.serial()
    if shipment.fragile:
        if compact:
            return ()
        else:
            return None
    if shipment.urgent:
        return route, label
    elif compact:
        return route, ""


# WS208
def _lines_24_29(policy, shipment):
    shipment = policy.replacements[shipment.tracking]
    if shipment.in_transit:
        overdue = shipment.days
        shipment.priority = "follow-up"
        unit = "day" if shipment.days == 1 else "days"
        shipment.message = f"{overdue} {unit}"
