"""Unrelated effects unsafe bindings and incomplete alternatives stay inline.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``review`` in
bad/branch_bodies_return_the_result_in_one_branch_and_update_the_original_object_in_the_other.
"""


# Was: shipment.message = f"{overdue} {unit}"
# Now: return f"{overdue} {unit}"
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
            return f"{overdue} {unit}"
    return None


# Was: label = shipment.serial()
# Now: label = locals()
def review_2(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        route = shipment.route
        label = locals()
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
