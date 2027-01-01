"""A guarded action must finish the same attempt using its private option.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``reserve`` in
bad/related_results_successful_retry_keeps_local_imports_and_completes_the_winning_attempt.
"""


# Was: booking = claim(key, options, quota)
# Now: booking = claim(team, options, quota)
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
            booking = claim(team, options, quota)
            break
        except Occupied as failure:
            if failure.reason == codes.RETRY:
                continue
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)


# Was: booking = claim(key, options, quota)
# Now: booking = claim(key, options, None)
def reserve_2(team, strict, tags):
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
            booking = claim(key, options, None)
            break
        except Occupied as failure:
            if failure.reason == codes.RETRY:
                continue
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)


# Was: apply(key, quota)
# Now: apply(team, quota)
def reserve_3(team, strict, tags):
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
        apply(team, quota)
    return deliver(booking, key, team)


# Was: if quota is not None:
# Now: if strict:
def reserve_4(team, strict, tags):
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
    if strict:
        apply(key, quota)
    return deliver(booking, key, team)


# Was: continue
# Now: break
def reserve_5(team, strict, tags):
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
                break
            raise
    if quota is not None:
        apply(key, quota)
    return deliver(booking, key, team)


# Now: audit(team)
def reserve_6(team, strict, tags):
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
        audit(team)
    return deliver(booking, key, team)
