"""A late read cannot become an eager unbound argument.

Identify validation that belongs to a computed result, even without a private
local.

Without a codec the original raises ValueError before reading payload.

Without a binding in the helper this would read a global or raise NameError.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: def transmit(payload, codec):
# Now: def transmit(ready, codec):
# Now: if ready:
# Now: payload = read()
def transmit(ready, codec):
    if ready:
        payload = read()
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    data = encode(pack(payload, codec))
    return publish(payload, data)


def transmit_2(payload, codec):
    try:
        if not codec:
            raise ValueError('missing')
        if not supported(codec):
            raise ValueError('unsupported')
        data = encode(pack(payload, codec, missing))
    except UnboundLocalError:
        data = default(payload)
    missing = 'new'
    return publish(data, missing)
