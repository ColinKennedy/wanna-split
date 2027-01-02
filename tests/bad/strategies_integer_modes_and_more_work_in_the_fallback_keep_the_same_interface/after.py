"""Integer modes and more work in the fallback keep the same interface.

Only a complete set of substantial alternatives justifies a dispatch plan.
"""


def profile(account, mode):
    """Explain a failed lookup or return the selected profile."""
    row: Record = {"mode": mode}
    if mode == 1:
        return _lines_11_17(account, row)
    if mode == 2:
        return _lines_19_24(account, row)
    return _lines_25_34(account, row)


# WS205
def _lines_11_17(account, row):
    alias = account.alias()
    if not alias:
        return None, "no alias"
    if reserved(alias):
        return None, f"reserved: {alias}"
    row["alias"] = alias
    return row, None


# WS205
def _lines_19_24(account, row):
    phone = lookup(account)
    if not phone:
        return None, "no number"
    row["phone"] = phone
    row["area"] = area(account)
    return row, None


# WS205
def _lines_25_34(account, row):
    address = account.address()
    if not address:
        return None, "no address"
    if pending(address):
        return None, 410
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, None
