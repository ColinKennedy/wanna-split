"""Keep the resolution in the branch that needs it.

Resolve one provisional value without hiding the caller's use of the request.
"""


def deliver(row, request, automatic):
    if automatic:
        key = request
        try:
            key = request.unique_id
        except AttributeError:
            pass
        if key is None:
            raise InvalidKey(request)
        key = canonical(key)
        publish(key, row)
    else:
        queue(row)
