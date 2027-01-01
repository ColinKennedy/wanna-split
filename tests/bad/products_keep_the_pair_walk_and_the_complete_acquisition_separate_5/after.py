"""Keep the pair walk and the complete acquisition separate.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``route`` in
bad/products_keep_the_pair_walk_and_the_complete_acquisition_separate.
"""


# Was: while unknown(parent):
# Now: while unknown(parent.pop()):
def route(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent.pop()):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    return _lines_26_32(store, parts)


# WS205
def _lines_26_32(store, parts):
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt
