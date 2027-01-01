"""Keep the pair walk and the complete acquisition separate.

Related products earn a shared boundary through their data dependencies.
"""


def route(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# Was: parent, part = peel(parent)
# Now: parent, part = other(parent)
def route_2(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = other(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# Was: if not part:
# Now: if not parts:
def route_3(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not parts:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# Was: parts = combine(part, parts)
# Now: parts = combine(part, parent)
def route_4(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parent)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# Was: while unknown(parent):
# Now: while unknown(parent.pop()):
def route_5(token):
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
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(handle)
    return receipt


# Was: handle, receipt = reserve(options=opts)
# Now: handle, receipt = reserve(options=parts)
def route_6(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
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


# Was: send(handle, store.read(parts))
# Now: send(handle, parts)
def route_7(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, parts)
    finally:
        release(handle)
    return receipt


# Was: send(handle, store.read(parts))
# Now: send(handle, store.pop(parts))
def route_8(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.pop(parts))
    finally:
        release(handle)
    return receipt


# Was: release(handle)
# Now: release(receipt)
def route_9(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    finally:
        release(receipt)
    return receipt


# Was: finally:
# Now: except Failure:
def route_10(token):
    if ready(token):
        return token
    parent, parts = peel(token)
    while unknown(parent):
        parent, part = peel(parent)
        if not part:
            break
        parts = combine(part, parts)
    if not allowed(parent):
        return token
    store = connect(parent)
    if not store.contains(parts):
        return token
    opts = prepare(parts)
    handle, receipt = reserve(options=opts)
    try:
        send(handle, store.read(parts))
    except Failure:
        release(handle)
    return receipt
