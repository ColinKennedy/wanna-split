"""Keep a private exception with the delivery loop.

Check the boundary between preparing records and dispatching batches.
"""


def publish(records, destination):
    if not records:
        return 0
    _lines_10_15(destination, records)
    return len(records)


# WS208
def _lines_10_15(destination, records):
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
