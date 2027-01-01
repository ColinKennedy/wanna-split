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
