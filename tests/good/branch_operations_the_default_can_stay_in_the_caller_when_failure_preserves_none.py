"""The default can stay in the caller when failure preserves none.

Leave selection in the caller, including enclosing loops and handlers.

``Was`` compares with ``measure`` in
bad/branch_operations_the_default_can_stay_in_the_caller_when_failure_preserves_none.
"""


# Was: amount = None
# Now: amount = 0
def measure(source):
    amount = 0
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: source = source.unpack()
# Now: amount = source.size
def measure_2(source):
    amount = None
    if source.compressed:
        amount = source.size
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: source = source.unpack()
# Now: del amount
def measure_3(source):
    amount = None
    if source.compressed:
        del amount
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: source = source.unpack()
# Now: for amount in source.records:
# Now: pass
def measure_4(source):
    amount = None
    if source.compressed:
        for amount in source.records:
            pass
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: if source.cached:
# Now: if (amount := source.cached):
def measure_5(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if (amount := source.cached):
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: elif source.available:
# Now: elif (amount := source.available):
def measure_6(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif (amount := source.available):
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: amount = lookup(key).size
# Now: amount = lookup(key, amount).size
def measure_7(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key, amount).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: pass
# Now: amount = source.fallback
def measure_8(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            amount = source.fallback
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: except (NotFound, Unsupported):
# Now: except NotFound as amount:
def measure_9(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except NotFound as amount:
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)


# Was: warn("stale")
# Now: return 0
def measure_10(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                return 0
    return max(0, amount or 0)


# Was: warn("stale")
# Now: warn(amount)
def measure_11(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key()
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn(amount)
    return max(0, amount or 0)


# Was: key = source.key()
# Now: key = source.key(); touch(source)
def measure_12(source):
    amount = None
    if source.compressed:
        source = source.unpack()
    if source.cached:
        amount = source.size
    elif source.available:
        try:
            key = source.key(); touch(source)
        except (NotFound, Unsupported):
            pass
        else:
            amount = lookup(key).size
            if source.stale:
                warn("stale")
    return max(0, amount or 0)
