"""Independent lookups can reuse the same scratch name.

Only a complete set of substantial alternatives justifies a dispatch plan.
"""


def profile(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        return _lines_11_17(account, row)
    if mode == "contact":
        return _lines_19_24(account, row)
    return _lines_25_32(account, row)


# WS205
def _lines_11_17(account, row):
    alias = account.alias()
    if not alias:
        return None, "no alias"
    if reserved(alias):
        return None, f"reserved: {alias}"
    row["alias"] = alias
    return row, ""


# WS205
def _lines_19_24(account, row):
    alias = lookup(account)
    if not alias:
        return None, "no number"
    row["phone"] = alias
    row["area"] = area(account)
    return row, ""


# WS205
def _lines_25_32(account, row):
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
        return _lines_39_45(account, row)
    elif mode == "contact":
        return _lines_47_52(account, row)
    else:
        return _lines_54_61(account, row)


# WS205
def _lines_39_45(account, row):
    alias = account.alias()
    if not alias:
        return None, "no alias"
    if reserved(alias):
        return None, f"reserved: {alias}"
    row["alias"] = alias
    return row, ""


# WS205
def _lines_47_52(account, row):
    alias = lookup(account)
    if not alias:
        return None, "no number"
    row["phone"] = alias
    row["area"] = area(account)
    return row, ""


# WS205
def _lines_54_61(account, row):
    alias = account.address()
    if not alias:
        return None, "no address"
    if expired(alias):
        return None, "expired"
    row["address"] = alias
    row["zone"] = zone(account)
    return row, ""
