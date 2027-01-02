"""No group for unrelated or partly shared writes.

One unpacked value can supply a whole family of related field writes.

``Was`` compares with ``Builder`` in
bad/fields_keep_all_dependent_writes_together_and_stop_before_the_next_field.

``Was`` compares with ``update`` in
bad/fields_the_source_and_object_can_be_different_inputs.
"""


# Was: clock.elapsed = hour * 60 + minute
# Now: clock.elapsed = [hour for hour in minute]
def update(clock, encoded):
    check_timezone(clock)
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = [hour for hour in minute]
