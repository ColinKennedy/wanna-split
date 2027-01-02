"""The derived value must be private and feed both fields.

A value used to build several related fields can disappear into the encoder.

``Was`` compares with ``publish`` in
bad/payload_leave_the_guard_and_delivery_in_the_caller.
"""


# Was: peak = max(item.score for item in items)
# Now: peak = rank(item.score * metadata.factor for item in items)
def publish(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = rank(item.score * metadata.factor for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()
