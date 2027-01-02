"""A plain lookup and a presence check do not need another name.

Resolve one provisional value without hiding the caller's use of the request.

``Was`` compares with ``run`` in
good/resolution_a_plain_lookup_and_a_presence_check_do_not_need_another_name.py.
"""


# Was: item = packages.latest(request)
# Was: if not item:
# Now: item = request.field
# Now: if item is None:
def run(request, options):
    item = request.field
    if item is None:
        raise Missing(request)
    trace(item)
    settings = configure(item, options)
    with apply(request, settings):
        launch()
