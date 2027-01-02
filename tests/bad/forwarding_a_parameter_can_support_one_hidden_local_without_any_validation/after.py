"""A parameter can support one hidden local without any validation.

Identify validation that belongs to a computed result, even without a private
local.

With only two uses, looking at the URL and then the default is already easy to
follow in the caller.
"""


def host_name(request):
    host = _lines_12_15(request)
    return strip_port(host).lower()


# WS201
def _lines_12_15(request):
    url = request.url
    host = parse(url, request.scheme).host
    if not host:
        host = request.default_host
    return host
