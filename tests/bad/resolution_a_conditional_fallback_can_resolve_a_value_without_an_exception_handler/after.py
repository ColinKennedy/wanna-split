"""A conditional fallback can resolve a value without an exception handler.

Resolve one provisional value without hiding the caller's use of the request.
"""


def book(requested, calendar):
    slot = _lines_8_13(calendar, requested)

    calendar.reserve(slot)
    return receipt(requested, slot)


# WS201
def _lines_8_13(calendar, requested):
    slot = requested
    if slot is None:
        slot = calendar.first_open()
    if slot is None:
        raise Unavailable()
    slot = localize(slot)
    return slot
