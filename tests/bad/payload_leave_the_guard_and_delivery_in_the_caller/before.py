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
    peak = max(item.score for item in items)
    message: str = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }, compact=True)
    destination.write(message)
    destination.flush()
