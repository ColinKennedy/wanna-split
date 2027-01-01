"""An assertion does not justify a lookup helper inside a simple loop.

A useful helper leaves another meaningful step in its caller.
"""


def pins(data):
    out = []
    for entry in data:
        target = lookup(entry['target'])
        assert target is not None
        out.append(Pin(target, entry['scope']))
    return tuple(out)
