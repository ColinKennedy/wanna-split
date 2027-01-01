"""A computed argument or a check of the contents can still earn a lookup.

Resolve one provisional value without hiding the caller's use of the request.
"""


def run(request):
    item = find(request['key'])
    if item is None:
        raise Missing(request)
    trace(item)
    return render(item)


def run_2(request):
    item = find(request)
    if not item.valid:
        raise Missing(request)
    trace(item)
    return render(item)
