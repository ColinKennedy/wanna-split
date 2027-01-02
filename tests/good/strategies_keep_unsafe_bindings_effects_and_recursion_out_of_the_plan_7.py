"""Keep unsafe bindings effects and recursion out of the plan.

Only a complete set of substantial alternatives justifies a dispatch plan.

``Was`` compares with ``profile`` in
bad/strategies_keep_setup_and_dispatch_visible_and_return_each_complete_alternative.
"""


# Was: row["area"] = area(account)
# Now: row[account.key()] = area(account)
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
            return None, "no number"
        row["phone"] = phone
        row[account.key()] = area(account)
        return row, ""
    address = account.address()
    if not address:
        return None, "no address"
    if expired(address):
        return None, "expired"
    row["address"] = address
    row["zone"] = zone(account)
    return row, ""
