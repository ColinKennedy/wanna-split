"""A different fallback or further work cannot be skipped.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``review`` in
bad/branch_bodies_return_the_result_in_one_branch_and_update_the_original_object_in_the_other.
"""


# Was: return None
# Now: if compact:
# Now: return None
def review(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        is_done, result = _lines_18_28(compact, shipment)
        if is_done:
            return result
    else:
        _lines_30_34(policy, shipment)
    if compact:
        return None


# WS207
def _lines_18_28(compact, shipment):
    route = shipment.route
    label = shipment.serial()
    if shipment.fragile:
        if compact:
            return True, ()
        else:
            return True, None
    if shipment.urgent:
        return True, (route, label)
    elif compact:
        return True, (route, "")
    return False, None


# WS209
def _lines_30_34(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"
