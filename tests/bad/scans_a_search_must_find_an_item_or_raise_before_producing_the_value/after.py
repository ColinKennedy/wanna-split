"""A search must find an item or raise before producing the value.

Complete scans can hide local decisions while leaving the caller's next step
visible.
"""


def post(team, identifier, events):
    mailbox = _lines_9_14(identifier, team)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# WS201
def _lines_9_14(identifier, team):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    return mailbox
