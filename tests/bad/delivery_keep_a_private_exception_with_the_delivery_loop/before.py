"""Keep a private exception with the delivery loop.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, destination):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return len(records)


def publish_2(records, destination):
    if not records:
        return 0
    batches = records.batches
    for batch in batches:
        for item in batch:
            try:
                send(destination, item)
            except OSError as problem:
                warn(item, problem.errno, problem)
    return len(records)
