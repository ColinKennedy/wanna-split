"""A single lookup or two setup statements do not earn a helper.

Identify validation that belongs to a computed result, even without a private
local.
"""


def display(request):
    url = request.url
    host = parse(url).host
    if not host:
        host = DEFAULT
    return render(host)
