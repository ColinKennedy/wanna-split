"""The earlier generator must be a temporary consumed by the real builtin.

Related results must earn their shared boundary in the first plan.

``Was`` compares with ``reserve`` in
bad/related_results_successful_retry_keeps_local_imports_and_completes_the_winning_attempt.
"""


# Was: if any(value in tags for value in ['closed', 'draft']):
# Now: all = store
# Now: if all(value in tags for value in ['closed', 'draft']):
def reserve(team, strict, tags):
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
