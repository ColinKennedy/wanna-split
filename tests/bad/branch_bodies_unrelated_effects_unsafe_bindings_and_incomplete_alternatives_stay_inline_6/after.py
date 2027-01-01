"""Unrelated effects unsafe bindings and incomplete alternatives stay inline.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``review`` in
bad/branch_bodies_return_the_result_in_one_branch_and_update_the_original_object_in_the_other.
"""


# Was: return route, label
# Now: return route, label, shipment.queue.popleft()
def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        return _lines_17_27(compact, shipment)
    else:
        _lines_29_33(policy, shipment)
    return None


# WS205
def _lines_17_27(compact, shipment):
    route = shipment.route
    label = shipment.serial()
    if shipment.fragile:
        if compact:
            return ()
        else:
            return None
    if shipment.urgent:
        return route, label, shipment.queue.popleft()
    elif compact:
        return route, ""


# WS209
def _lines_29_33(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"
