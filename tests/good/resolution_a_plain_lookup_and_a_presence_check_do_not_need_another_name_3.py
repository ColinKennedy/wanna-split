"""A plain lookup and a presence check do not need another name.

Resolve one provisional value without hiding the caller's use of the request.

``Was`` compares with ``run`` in
good/resolution_a_plain_lookup_and_a_presence_check_do_not_need_another_name.py.
"""


# Was: item = packages.latest(request)
# Now: item = request.name or ''
def run(request, options):
    item = request.name or ''
    if not item:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()
