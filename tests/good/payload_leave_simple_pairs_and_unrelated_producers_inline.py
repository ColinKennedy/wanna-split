"""Leave simple pairs and unrelated producers inline.

A value used to build several related fields can disappear into the encoder.
"""


def publish(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode(peak)
    destination.write(message)


def publish_2(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak})
    destination.write(message)


def publish_3(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak, 'scaled': normalize(items, peak)})
    destination.write(message)


def publish_4(items, destination, metadata):
    peak = max(item.score for item in items)
    message = {'peak': peak, 'scaled': normalize(items, peak), 'data': [x.score for x in items]}
    destination.write(message)


def publish_5(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak, 'scaled': compute(), 'data': [x.score for x in items]})
    destination.write(message)


def publish_6(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak, 'scaled': normalize(items, peak), 'data': [x.score for x in metadata]})
    destination.write(message)


def publish_7(items, destination, metadata):
    peak = max(item.score for item in items)
    message = encode({'peak': peak, 'scaled': normalize(items, peak), 'data': [x for x in items]})
    destination.write(message)
