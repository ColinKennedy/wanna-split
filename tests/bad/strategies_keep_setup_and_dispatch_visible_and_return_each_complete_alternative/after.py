"""Keep setup and dispatch visible and return each complete alternative.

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
    phone = lookup(account)
    if not phone:
        return None, "no number"
    row["phone"] = phone
    row["area"] = area(account)
    return row, ""


# WS205
def _lines_25_32(account, row):
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""
