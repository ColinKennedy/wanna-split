"""A different fallback or further work cannot be skipped.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``review`` in
bad/branch_bodies_return_the_result_in_one_branch_and_update_the_original_object_in_the_other.
"""


# Was: return None
# Now: return finish()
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
        _lines_29_33(policy, shipment)
    return finish()


# WS209
def _lines_29_33(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: return None
# Now: if compact:
# Now: return None
def review_2(shipment, policy):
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
        _lines_57_61(policy, shipment)
    if compact:
        return None


# WS209
def _lines_57_61(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"
