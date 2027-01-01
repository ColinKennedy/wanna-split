"""Rebinding does not license mutating the input.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: data = encode(pack(payload, codec))
# Was: return publish(payload, data)
# Now: payload += encode(pack(payload, codec))
# Now: return publish(payload)
def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    payload += encode(pack(payload, codec))
    return publish(payload)


# Was: data = encode(pack(payload, codec))
# Was: return publish(payload, data)
# Now: payload.value = encode(pack(payload, codec))
# Now: return publish(payload)
def transmit_2(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    payload.value = encode(pack(payload, codec))
    return publish(payload)
