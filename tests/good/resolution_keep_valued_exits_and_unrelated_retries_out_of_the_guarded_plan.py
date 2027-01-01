"""Keep valued exits and unrelated retries out of the guarded plan.

Resolve one provisional value without hiding the caller's use of the request.
"""


def install(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return candidate
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)


# Was: return candidate
# Was: return
# Now: return
# Now: return False
def install_2(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return False
    value = entry.value
    record(value)
    index.register(value)


# Was: return candidate
# Was: entry = index.lookup(key)
# Now: return
# Now: entry = index.lookup(index.primary)
def install_3(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(index.primary)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)


# Was: return candidate
# Was: entry = index.lookup(DEFAULT)
# Now: return
# Now: entry = index.find(DEFAULT)
def install_4(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.find(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)


# Was: option = normalize(candidate)
# Was: return candidate
# Now: option = index.pop(candidate)
# Now: return
def install_5(index):
    key = DEFAULT
    for candidate in index.users():
        option = index.pop(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)


# Was: return candidate
# Was: record(value)
# Now: return
# Now: record(value, key)
def install_6(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
        if option.active:
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value, key)
    index.register(value)


# Was: return candidate
# Was: if option.active:
# Now: return
def install_7(index):
    key = DEFAULT
    for candidate in index.users():
        option = normalize(candidate)
        if option.blocked:
            return
            key = option.name
    entry = index.lookup(key)
    if entry is None or not entry.valid:
        entry = index.lookup(DEFAULT)
        if entry is None or not entry.valid:
            return
    value = entry.value
    record(value)
    index.register(value)
