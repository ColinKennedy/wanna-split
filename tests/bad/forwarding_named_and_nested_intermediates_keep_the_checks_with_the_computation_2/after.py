"""Named and nested intermediates keep the checks with the computation.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: data = encode(pack(payload, codec))
# Now: packed = pack(payload, codec)
# Now: data = encode(packed)
def transmit(payload, codec):
    data = _lines_15_20(codec, payload)
    return publish(payload, data)


# WS202
def _lines_15_20(codec, payload):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    packed = pack(payload, codec)
    data = encode(packed)
    return data
