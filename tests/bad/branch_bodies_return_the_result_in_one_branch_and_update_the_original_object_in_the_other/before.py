"""Return the result in one branch and update the original object in the other.

The caller retains every decision. A plan covers all corresponding bodies.
"""


def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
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
    else:
        overdue = policy.days[shipment.tracking]
        if shipment.in_transit and overdue > 0:
            shipment.priority = "follow-up"
            unit = "day" if overdue == 1 else "days"
            shipment.message = f"{overdue} {unit}"
    return None
