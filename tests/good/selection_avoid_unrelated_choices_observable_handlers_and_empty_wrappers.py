"""Avoid unrelated choices observable handlers and empty wrappers.

Keep the default and the failure policy together when selecting a record.

``Was`` compares with ``send`` in
bad/selection_select_from_a_field_or_a_fallible_lookup_without_moving_the_caller.
"""


# Was: recipient = None
# Now: recipient = load()
def send(request):
    recipient = load()
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: if request.mode == request.direct:
# Now: if request.mode == request.recent:
def send_2(request):
    recipient = None
    if request.mode == request.recent:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: elif request.mode == request.recent:
# Now: elif request.priority == request.recent:
def send_3(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.priority == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: recipient = request.contact
# Now: recipient = DEFAULT
def send_4(request):
    recipient = None
    if request.mode == request.direct:
        recipient = DEFAULT
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: recipient = request.history.contacts()[-1]
# Now: recipient = DEFAULT
def send_5(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = DEFAULT
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: recipient = request.history.contacts()[-1]
# Now: recipient = request.contact
def send_6(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.contact
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: recipient = request.history.contacts()[-1]
# Now: another = request.history.contacts()[-1]
def send_7(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            another = request.history.contacts()[-1]
        except IndexError:
            pass
    record(request, recipient)
    return deliver(recipient)


# Was: pass
# Now: log(request)
def send_8(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            log(request)
    record(request, recipient)
    return deliver(recipient)


# Was: pass
# Now: raise
def send_9(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            raise
    record(request, recipient)
    return deliver(recipient)


# Now: finally:
# Now: log()
def send_10(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
        finally:
            log()
    record(request, recipient)
    return deliver(recipient)


# Was: record(request, recipient)
# Was: return deliver(recipient)
# Now: return recipient
def send_11(request):
    recipient = None
    if request.mode == request.direct:
        recipient = request.contact
    elif request.mode == request.recent:
        try:
            recipient = request.history.contacts()[-1]
        except IndexError:
            pass
    return recipient
