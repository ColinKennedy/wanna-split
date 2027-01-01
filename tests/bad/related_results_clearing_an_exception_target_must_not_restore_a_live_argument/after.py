"""Clearing an exception target must not restore a live argument.

Related results must earn their shared boundary in the first plan.

An exception confined to its handler should still move with the retry.

``Was`` compares with ``reserve`` in
bad/related_results_successful_retry_keeps_local_imports_and_completes_the_winning_attempt.
"""


# Was: except Missing:
# Now: except Missing as failure:
def reserve(team, strict, tags):
    if any(value in tags for value in ['closed', 'draft']):
        raise Unavailable(team)
    booking, key = _lines_17_36(strict, team)
    return deliver(booking, key, team)


# WS213
def _lines_17_36(strict, team):
    import codes
    import tokens
    try:
        quota = defaults(team)
    except Missing as failure:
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
    return (booking, key)
