"""Leave the guard and delivery in the caller.

A value used to build several related fields can disappear into the encoder.
"""


# Was: message = encode({
# Was: }).replace("<", "&lt;")
# Now: message: str = encode({
# Now: }, compact=True)
def publish(items, destination, metadata):
    if not items:
        raise EmptyReport()
    message = _lines_14_21(items, metadata)
    destination.write(message)
    destination.flush()


# WS201
def _lines_14_21(items, metadata):
    peak = max(item.score for item in items)
    message: str = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }, compact=True)
    return message


def publish_2(items, destination, metadata):
    if not items:
        raise EmptyReport()
    message = _lines_29_36(items, metadata)
    destination.write(message)
    destination.flush()


# WS201
def _lines_29_36(items, metadata):
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    return message


def publish_3(items, destination, metadata):
    if not items:
        raise EmptyReport()
    message = _lines_44_51(items, metadata)
    with monitor():
        destination.write(message)
    destination.flush()


# WS201
def _lines_44_51(items, metadata):
    peak = rank(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    return message
