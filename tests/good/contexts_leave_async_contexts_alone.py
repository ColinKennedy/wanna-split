"""Leave async contexts alone.

A manager may suppress an exception even when its name gives no hint.
"""


async def publish(item, sink):
    if sink:
        with sink.guard():
            with log() as stream:
                stream.write(item)
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    announce()
    async with sink:
        sink.write(label)
