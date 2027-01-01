"""An explicit chain returns three helpers as one plan.

Only a complete set of substantial alternatives justifies a dispatch plan.
"""


def profile(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == "public":
        return _lines_11_17(account, row)
    elif mode == "contact":
        return _lines_19_24(account, row)
    else:
        return _lines_26_33(account, row)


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
    phone = lookup(account)
    if not phone:
        return None, "no number"
    row["phone"] = phone
    row["area"] = area(account)
    return row, ""


# WS205
def _lines_26_33(account, row):
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""
