"""A dispatch loop cannot hide a deletion or clear another binding.

Check the boundary between preparing records and dispatching batches.

``Was`` compares with ``publish`` in
bad/delivery_keep_a_private_exception_with_the_delivery_loop.
"""


# Now: del error
def publish(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
            del error
    return len(records)


# Now: del payload
def publish_2(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
        del payload
    return len(records)


# Now: report(error)
def publish_3(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
        report(error)
    return len(records)


# Now: error = None
def publish_4(records, destination):
    if not records:
        return 0
    for item in records:
        error = None
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return len(records)


# Was: def publish(records, destination):
# Now: def publish(records, destination, error):
def publish_5(records, destination, error):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return len(records)


# Was: def publish(records, destination):
# Was: return len(records)
# Now: def publish(records, destination, error):
# Now: return error
def publish_6(records, destination, error):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return error


# Was: return len(records)
# Now: def status():
# Now: return error
# Now: return status
def publish_7(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    def status():
        return error
    return status
