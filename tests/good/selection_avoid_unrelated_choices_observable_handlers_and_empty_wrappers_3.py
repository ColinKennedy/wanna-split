"""Avoid unrelated choices observable handlers and empty wrappers.

Keep the default and the failure policy together when selecting a record.

``Was`` compares with ``send`` in
bad/selection_select_from_a_field_or_a_fallible_lookup_without_moving_the_caller.
"""


# Was: elif request.mode == request.recent:
# Now: elif request.priority == request.recent:
def send(request):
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
