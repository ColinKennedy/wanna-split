"""Successful retry keeps local imports and completes the winning attempt.

Related results must earn their shared boundary in the first plan.
"""


def reserve(team, strict, tags):
    if any(value in tags for value in ['closed', 'draft']):
        raise Unavailable(team)
    import codes
    import tokens
    try:
        quota = defaults(team)
    except Missing:
        quota = None
    options = DEFAULT
    if strict:
        options |= VERIFY
    while True:
        key = tokens.issue(team)
        try:
            booking = claim(key, options, quota)
            break
        except Occupied as failure:
            if failure.reason == codes.RETRY:
                continue
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)


# Was: if any(value in tags for value in ['closed', 'draft']):
# Now: if all(value in tags for value in ['closed', 'draft']):
def reserve_2(team, strict, tags):
    if all(value in tags for value in ['closed', 'draft']):
        raise Unavailable(team)
    import codes
    import tokens
    try:
        quota = defaults(team)
    except Missing:
        quota = None
    options = DEFAULT
    if strict:
        options |= VERIFY
    while True:
        key = tokens.issue(team)
        try:
            booking = claim(key, options, quota)
            break
        except Occupied as failure:
            if failure.reason == codes.RETRY:
                continue
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)
