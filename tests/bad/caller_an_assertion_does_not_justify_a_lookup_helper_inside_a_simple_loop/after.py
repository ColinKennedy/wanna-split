"""An assertion does not justify a lookup helper inside a simple loop.

A useful helper leaves another meaningful step in its caller.

``Was`` compares with ``pins`` in
good/caller_an_assertion_does_not_justify_a_lookup_helper_inside_a_simple_loop_2.py.
"""


# Was: assert target is not None
# Now: if target is None:
# Now: raise ValueError('missing target')
def pins(data):
    out = []
    for entry in data:
        target = _lines_16_18(entry)
        out.append(Pin(target, entry['scope']))
    return tuple(out)


# WS202
def _lines_16_18(entry):
    target = lookup(entry['target'])
    if target is None:
        raise ValueError('missing target')
    return target
