"""Leave the guard and delivery in the caller.

A value used to build several related fields can disappear into the encoder.
"""


def publish(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = rank(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    with monitor():
        destination.write(message)
    destination.flush()
