"""A parameter needed elsewhere is not just forwarded.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: return publish(payload, data)
# Now: return publish(payload, data, codec)
def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    data = encode(pack(payload, codec))
    return publish(payload, data, codec)
