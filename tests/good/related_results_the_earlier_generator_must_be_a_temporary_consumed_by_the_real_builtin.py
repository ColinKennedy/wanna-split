"""The earlier generator must be a temporary consumed by the real builtin.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``reserve`` in
bad/related_results_successful_retry_keeps_local_imports_and_completes_the_winning_attempt.
"""


# Was: def reserve(team, strict, tags):
# Now: def reserve(team, strict, tags, any):
def reserve(team, strict, tags, any):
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
# Now: all = store
# Now: if all(value in tags for value in ['closed', 'draft']):
def reserve_2(team, strict, tags):
    all = store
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


# Was: if any(value in tags for value in ['closed', 'draft']):
# Now: if store(value in tags for value in ['closed', 'draft']):
def reserve_3(team, strict, tags):
    if store(value in tags for value in ['closed', 'draft']):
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
# Now: if any((valid := value in tags) for value in ['closed', 'draft']):
def reserve_4(team, strict, tags):
    if any((valid := value in tags) for value in ['closed', 'draft']):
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
# Now: if any(value in tags for value in ['open', current()]):
def reserve_5(team, strict, tags):
    if any(value in tags for value in ['open', current()]):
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
