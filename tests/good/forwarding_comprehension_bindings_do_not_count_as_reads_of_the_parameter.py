"""Comprehension bindings do not count as reads of the parameter.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: if not supported(codec):
# Now: if not all([supported(codec) for codec in payload]):
def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not all([supported(codec) for codec in payload]):
        raise ValueError('unsupported')
    data = encode(pack(payload, codec))
    return publish(payload, data)


# Was: data = encode(pack(payload, codec))
# Now: data = encode(pack([codec for codec in payload]))
def transmit_2(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    data = encode(pack([codec for codec in payload]))
    return publish(payload, data)
