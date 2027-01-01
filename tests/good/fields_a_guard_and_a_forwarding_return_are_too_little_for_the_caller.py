"""A guard and a forwarding return are too little for the caller.

One unpacked value can supply a whole family of related field writes.

``Was`` compares with ``update`` in
bad/fields_the_source_and_object_can_be_different_inputs.
"""


# Was: check_timezone(clock)
def update(clock, encoded):
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute


# Was: check_timezone(clock)
# Now: return clock
def update_2(clock, encoded):
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
    return clock


# Was: check_timezone(clock)
# Now: if not encoded:
# Now: raise ValueError()
def update_3(clock, encoded):
    if not encoded:
        raise ValueError()
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
