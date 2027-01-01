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


# Was: host = parse(url).host
# Was: if not host:
# Was: host = DEFAULT
# Now: host = parse(url, request.default_host)
def display_2(request):
    url = request.url
    host = parse(url, request.default_host)
    return render(host)


def prepare(cls):
    value = len(cls.__members__)
    member = int.__new__(cls, value)
    member._value_ = value
    member.description = describe(member)
    return member
