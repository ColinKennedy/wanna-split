"""Independent lookups can reuse the same scratch name.

Only a complete set of substantial alternatives justifies a dispatch plan.
"""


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
    if mode == "contact":
        alias = lookup(account)
        if not alias:
            return None, "no number"
        row["phone"] = alias
        row["area"] = area(account)
        return row, ""
    alias = account.address()
    if not alias:
        return None, "no address"
    if expired(alias):
        return None, "expired"
    row["address"] = alias
    row["zone"] = zone(account)
    return row, ""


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
    elif mode == "contact":
        alias = lookup(account)
        if not alias:
            return None, "no number"
        row["phone"] = alias
        row["area"] = area(account)
        return row, ""
    else:
        alias = account.address()
        if not alias:
            return None, "no address"
        if expired(alias):
            return None, "expired"
        row["address"] = alias
        row["zone"] = zone(account)
        return row, ""
