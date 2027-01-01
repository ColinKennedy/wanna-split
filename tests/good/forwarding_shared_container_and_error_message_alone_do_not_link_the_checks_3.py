"""Shared container and error message alone do not link the checks.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``transmit`` in
bad/forwarding_named_and_nested_intermediates_keep_the_checks_with_the_computation.
"""


# Was: if not supported(codec):
# Was: raise ValueError('unsupported')
# Now: if not supported(payload):
# Now: raise ValueError(codec)
def transmit(payload, codec):
    if not codec:
        raise ValueError('missing')
    if not supported(payload):
        raise ValueError(codec)
    data = encode(pack(payload, codec))
    return publish(payload, data)
