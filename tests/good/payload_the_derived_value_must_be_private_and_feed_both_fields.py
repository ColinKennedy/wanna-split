"""The derived value must be private and feed both fields.

A value used to build several related fields can disappear into the encoder.

``Was`` compares with ``publish`` in
bad/payload_leave_the_guard_and_delivery_in_the_caller.
"""


# Was: "scaled": normalize(items, peak),
# Now: "scaled": normalize(items, metadata),
def publish(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, metadata),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()


# Was: "scaled": normalize(items, peak),
# Now: "scaled": normalize(metadata, peak),
def publish_2(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(metadata, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()


# Was: "peak": peak,
# Now: "peak": metadata,
def publish_3(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": metadata,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()


# Was: destination.flush()
# Now: destination.log(peak)
def publish_4(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in items)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.log(peak)


# Was: peak = max(item.score for item in items)
# Now: peak = rank(item.score * metadata.factor for item in items)
def publish_5(items, destination, metadata):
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


# Was: peak = max(item.score for item in items)
# Now: peak = max(item.score for item in metadata)
def publish_6(items, destination, metadata):
    if not items:
        raise EmptyReport()
    peak = max(item.score for item in metadata)
    message = encode({
        "scores": [item.score for item in items],
        "scaled": normalize(items, peak),
        "peak": peak,
        "metadata": metadata,
        "evidence": [details(item) for item in items],
    }).replace("<", "&lt;")
    destination.write(message)
    destination.flush()
