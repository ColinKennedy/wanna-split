"""Return the result in one branch and update the original object in the other.

The caller retains every decision. A plan covers all corresponding bodies.
"""


def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        return _lines_12_22(shipment, compact)
    else:
        _lines_24_28(shipment, policy)
    return None


# WS205
def _lines_12_22(shipment, compact):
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


# WS209, changes shipment
def _lines_24_28(shipment, policy):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"
