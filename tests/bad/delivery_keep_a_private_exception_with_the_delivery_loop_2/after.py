"""Keep a private exception with the delivery loop.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, destination):
    if not records:
        return 0
    _lines_10_16(destination, records)
    return len(records)


# WS208
def _lines_10_16(destination, records):
    batches = records.batches
    for batch in batches:
        for item in batch:
            try:
                send(destination, item)
            except OSError as problem:
                warn(item, problem.errno, problem)
