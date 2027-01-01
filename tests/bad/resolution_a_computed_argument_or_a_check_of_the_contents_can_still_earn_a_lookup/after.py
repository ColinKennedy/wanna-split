"""A computed argument or a check of the contents can still earn a lookup.

Resolve one provisional value without hiding the caller's use of the request.
"""


def run(request):
    item = _lines_8_10(request)
    trace(item)
    return render(item)


# WS202
def _lines_8_10(request):
    item = find(request['key'])
    if item is None:
        raise Missing(request)
    return item


def run_2(request):
    item = _lines_16_18(request)
    trace(item)
    return render(item)


# WS202
def _lines_16_18(request):
    item = find(request)
    if not item.valid:
        raise Missing(request)
    return item
