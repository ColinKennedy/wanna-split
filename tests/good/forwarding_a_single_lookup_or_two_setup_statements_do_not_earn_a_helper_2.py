"""A single lookup or two setup statements do not earn a helper.

Identify validation that belongs to a computed result, even without a private
local.

``Was`` compares with ``display`` in
good/forwarding_a_single_lookup_or_two_setup_statements_do_not_earn_a_helper.py.
"""


# Was: host = parse(url).host
# Was: if not host:
# Was: host = DEFAULT
# Now: host = parse(url, request.default_host)
def display(request):
    url = request.url
    host = parse(url, request.default_host)
    return render(host)
