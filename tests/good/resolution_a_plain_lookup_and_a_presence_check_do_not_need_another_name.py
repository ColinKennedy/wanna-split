"""A plain lookup and a presence check do not need another name.

Resolve one provisional value without hiding the caller's use of the request.
"""


def run(request, options):
    item = packages.latest(request)
    if not item:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()


# Was: item = packages.latest(request)
# Was: if not item:
# Now: item = request.field
# Now: if item is None:
def run_2(request, options):
    item = request.field
    if item is None:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()


# Was: item = packages.latest(request)
# Now: item = request.name or ''
def run_3(request, options):
    item = request.name or ''
    if not item:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()


# Was: item = packages.latest(request)
# Now: item = request.read(1)
def run_4(request, options):
    item = request.read(1)
    if not item:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()
