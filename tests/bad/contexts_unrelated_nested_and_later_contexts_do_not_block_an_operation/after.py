"""Unrelated nested and later contexts do not block an operation.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(item, sink):
    if sink:
        with sink.guard():
            with log() as stream:
                stream.write(item)
    label = _lines_12_14(item)
    announce()
    with sink:
        sink.write(label)


# WS201
def _lines_12_14(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
