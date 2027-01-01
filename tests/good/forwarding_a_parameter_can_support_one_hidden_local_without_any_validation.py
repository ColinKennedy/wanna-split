"""A parameter can support one hidden local without any validation.

Identify validation that belongs to a computed result, even without a private
local.

With only two uses, looking at the URL and then the default is already easy to
follow in the caller.

``Was`` compares with ``host_name`` in
bad/forwarding_a_parameter_can_support_one_hidden_local_without_any_validation.
"""


# Was: host = parse(url, request.scheme).host
# Now: host = parse(url).host
def host_name(request):
    url = request.url
    host = parse(url).host
    if not host:
        host = request.default_host
    return strip_port(host).lower()


# Was: return strip_port(host).lower()
# Now: return strip_port(host, request)
def host_name_2(request):
    url = request.url
    host = parse(url, request.scheme).host
    if not host:
        host = request.default_host
    return strip_port(host, request)


# Was: return strip_port(host).lower()
# Now: return strip_port(host) if request.enabled else None
def host_name_3(request):
    url = request.url
    host = parse(url, request.scheme).host
    if not host:
        host = request.default_host
    return strip_port(host) if request.enabled else None
