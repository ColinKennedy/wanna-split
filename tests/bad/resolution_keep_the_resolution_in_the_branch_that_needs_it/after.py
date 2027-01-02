"""Keep the resolution in the branch that needs it.

Resolve one provisional value without hiding the caller's use of the request.
"""


def deliver(row, request, automatic):
    if automatic:
        key = _lines_9_16(request)
        publish(key, row)
    else:
        queue(row)


# WS202
def _lines_9_16(request):
    key = request
    try:
        key = request.unique_id
    except AttributeError:
        pass
    if key is None:
        raise InvalidKey(request)
    key = canonical(key)
    return key
