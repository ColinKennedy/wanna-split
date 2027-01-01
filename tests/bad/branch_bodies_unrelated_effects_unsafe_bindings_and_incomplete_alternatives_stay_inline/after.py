"""Unrelated effects unsafe bindings and incomplete alternatives stay inline.

The caller retains every decision. A plan covers all corresponding bodies.

``Was`` compares with ``review`` in
bad/branch_bodies_return_the_result_in_one_branch_and_update_the_original_object_in_the_other.
"""


# Was: shipment.message = f"{overdue} {unit}"
# Now: policy.message = f"{overdue} {unit}"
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
    return None


# WS209
def _lines_29_33(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        policy.message = f"{overdue} {unit}"


# Was: shipment.priority = "follow-up"
# Now: shipment.message = "follow-up"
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
        _lines_56_60(policy, shipment)
    return None


# WS209
def _lines_56_60(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.message = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: label = shipment.serial()
# Now: label = review(shipment, policy)
def review_3(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        route = shipment.route
        label = review_3(shipment, policy)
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
        _lines_83_87(policy, shipment)
    return None


# WS209
def _lines_83_87(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: label = shipment.serial()
# Now: label = shipment.labels.pop()
def review_4(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        route = shipment.route
        label = shipment.labels.pop()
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
        _lines_110_114(policy, shipment)
    return None


# WS209
def _lines_110_114(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: overdue = policy.days[shipment.tracking]
# Now: overdue = policy.pop(shipment.tracking)
def review_5(shipment, policy):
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
        _lines_137_141(policy, shipment)
    return None


# WS209
def _lines_137_141(policy, shipment):
    overdue = policy.pop(shipment.tracking)
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: return route, label
# Now: return route, label, shipment.queue.popleft()
def review_6(shipment, policy):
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
            return route, label, shipment.queue.popleft()
        elif compact:
            return route, ""
    else:
        _lines_164_168(policy, shipment)
    return None


# WS209
def _lines_164_168(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: if shipment.urgent:
# Now: if (seen := shipment.urgent):
def review_7(shipment, policy):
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
        if (seen := shipment.urgent):
            return route, label
        elif compact:
            return route, ""
    else:
        _lines_191_195(policy, shipment)
    return None


# WS209
def _lines_191_195(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Now: shipment.priority = 1
def review_8(shipment, policy):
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
        shipment.priority = 1
        if shipment.urgent:
            return route, label
        elif compact:
            return route, ""
    else:
        _lines_218_222(policy, shipment)
    return None


# WS209
def _lines_218_222(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Now: label = 'initial'
def review_9(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    label = 'initial'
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
        _lines_245_249(policy, shipment)
    return None


# WS209
def _lines_245_249(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: compact = policy.hide_details()
# Now: if shipment.tracked:
# Now: compact = policy.hide_details()
def review_10(shipment, policy):
    if shipment.pending:
        return None
    if shipment.tracked:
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
        _lines_274_278(policy, shipment)
    return None


# WS209
def _lines_274_278(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: else:
# Now: elif shipment.ready:
def review_11(shipment, policy):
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
    elif shipment.ready:
        _lines_301_305(policy, shipment)
    return None


# WS209
def _lines_301_305(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"


# Was: route = shipment.route
# Now: route, region = shipment.route
def review_12(shipment, policy):
    if shipment.pending:
        return None
    compact = policy.hide_details()
    if shipment.is_partial:
        route, region = shipment.route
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
        _lines_328_332(policy, shipment)
    return None


# WS209
def _lines_328_332(policy, shipment):
    overdue = policy.days[shipment.tracking]
    if shipment.in_transit and overdue > 0:
        shipment.priority = "follow-up"
        unit = "day" if overdue == 1 else "days"
        shipment.message = f"{overdue} {unit}"
