"""Named and nested intermediates keep the checks with the computation.

Identify validation that belongs to a computed result, even without a private
local.
"""


def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    data = encode(pack(payload, codec))
    return publish(payload, data)


# Was: data = encode(pack(payload, codec))
# Now: packed = pack(payload, codec)
# Now: data = encode(packed)
def transmit_2(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    packed = pack(payload, codec)
    data = encode(packed)
    return publish(payload, data)
