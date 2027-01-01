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
