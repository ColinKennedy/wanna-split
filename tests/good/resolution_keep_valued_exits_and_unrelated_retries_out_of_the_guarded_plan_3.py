"""Keep valued exits and unrelated retries out of the guarded plan.

Resolve one provisional value without hiding the caller's use of the request.

``Was`` compares with ``install`` in
good/resolution_keep_valued_exits_and_unrelated_retries_out_of_the_guarded_plan.py.
"""


# Was: return candidate
# Was: entry = index.lookup(key)
# Now: return
# Now: entry = index.lookup(index.primary)
def install(index):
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
