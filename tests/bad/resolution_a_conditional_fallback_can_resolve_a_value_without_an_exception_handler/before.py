"""A conditional fallback can resolve a value without an exception handler.

Resolve one provisional value without hiding the caller's use of the request.
"""


def book(requested, calendar):
    slot = requested
    if slot is None:
        slot = calendar.first_open()
    if slot is None:
        raise Unavailable()
    slot = localize(slot)

    calendar.reserve(slot)
    return receipt(requested, slot)
