"""Select from a field or a fallible lookup without moving the caller.

Keep the default and the failure policy together when selecting a record.
"""


def send(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)
