"""Keep the pair walk and the complete acquisition separate.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``route`` in
bad/products_keep_the_pair_walk_and_the_complete_acquisition_separate.
"""


# Was: handle, receipt = reserve(options=opts)
# Now: handle, receipt = reserve(options=parts)
def route(token):
    if ready(token):
        return token
    parent, parts = _lines_15_20(token)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=parts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# WS213
def _lines_15_20(token):
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    return (parent, parts)
