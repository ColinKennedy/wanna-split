"""Select from a field or a fallible lookup without moving the caller.

Keep the default and the failure policy together when selecting a record.
"""


def send(request):
    recipient = _lines_8_15(request)
    record(request, recipient)
    return deliver(recipient)


# WS202
def _lines_8_15(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    return recipient


def send_2(request):
    recipient = _lines_21_28(request)
    record(request, recipient)
    return deliver(recipient)


# WS202
def _lines_21_28(request):
    recipient = 0
    if request.mode == 1:
        recipient = request.contact
    elif request.mode == 2:
        try:
            recipient = request.history.contacts()[-1]
        except:
            pass
    return recipient
