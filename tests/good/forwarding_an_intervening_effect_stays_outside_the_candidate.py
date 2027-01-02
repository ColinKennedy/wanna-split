"""An intervening effect stays outside the candidate.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Now: log(payload)
def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(codec):
        raise ValueError('unsupported')
    log(payload)
    data = encode(pack(payload, codec))
    return publish(payload, data)
