"""One unrelated or incomplete alternative disqualifies the group.

Only a complete set of substantial alternatives justifies a dispatch plan.

``Was`` compares with ``profile`` in
bad/strategies_keep_setup_and_dispatch_visible_and_return_each_complete_alternative.
"""


# Was: if mode == "contact":
# Now: if account == "contact":
def profile(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if account == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: if mode == "contact":
# Now: if mode == "public":
def profile_2(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "public":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: if not phone:
# Now: if not account:
def profile_3(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not account:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: phone = lookup(account)
# Now: phone = lookup(mode)
def profile_4(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(mode)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: row["phone"] = phone
# Now: row["phone"] = lookup(account)
def profile_5(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = lookup(account)
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: row["area"] = area(account)
# Now: 
def profile_6(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: return None, "no number"
# Now: return phone
def profile_7(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return phone
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: return row, ""
# Now: return row, None
def profile_8(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, None
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


# Was: return row, ""
# Now: return phone, ""
def profile_9(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return phone, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""


def profile_10(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row
    if mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row
