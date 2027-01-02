"""Keep a private exception with the delivery loop.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, destination):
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
