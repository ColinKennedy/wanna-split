"""Keep the local binding of an earlier context read.

A manager may suppress an exception even when its name gives no hint.
"""


def publish(item, sink):
    if sink:
        with sink.guard():
            with log() as stream:
                stream.write(name)
    name = item.name
    raw = name.lower()
    normalized = raw.strip()
    label = normalized.upper()
    announce()
    with sink:
        sink.write(label)
