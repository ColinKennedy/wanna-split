"""Leave simple pairs and unrelated producers inline.

A value used to build several related fields can disappear into the encoder.
"""


def publish(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak, 'scaled': normalize(items, peak), 'data': [x.score for x in metadata]})
    destination.write(message)
