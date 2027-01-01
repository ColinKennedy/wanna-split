"""The source and object can be different inputs.

One unpacked value can supply a whole family of related field writes.
"""


def update(clock, encoded):
    check_timezone(clock)
    _lines_9_12(clock, encoded)


# WS208
def _lines_9_12(clock, encoded):
    hour, minute = unpack(encoded)
    clock.hour = hour
    clock.minute = minute
    clock.elapsed = hour * 60 + minute
