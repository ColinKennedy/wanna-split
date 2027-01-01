"""Keep the pair walk and the complete acquisition separate.

Related products earn a shared boundary through their data dependencies.
"""


def route(token):
    if ready(token):
        return token
    parent, parts = _lines_10_15(token)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    return _lines_21_27(store, parts)


# WS213
def _lines_10_15(token):
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    return (parent, parts)


# WS205
def _lines_21_27(store, parts):
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt
