"""Reject trailing code or reads outside the owning branch.

Only a complete set of substantial alternatives justifies a dispatch plan.
"""


def profile_4(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode, "old": phone}
    if mode == "public":
        alias = account.alias()
        if not alias:
            return None, "no alias"
        if reserved(alias):
            return None, f"reserved: {alias}"
        row["alias"] = alias
        return row, ""
    elif mode == "contact":
        phone = lookup(account)
        if not phone:
            return None, "no number"
        row["phone"] = phone
        row["area"] = area(account)
        return row, ""
    else:
        address = account.address()
        if not address:
            return None, "no address"
        if expired(address):
            return None, "expired"
        row["address"] = address
        row["zone"] = zone(account)
        return row, ""
