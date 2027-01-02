"""A search must find an item or raise before producing the value.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``post`` in
bad/scans_a_search_must_find_an_item_or_raise_before_producing_the_value.
"""


# Was: mailbox = address(team, member)
# Now: mailbox = address(team, member, 'events' in dir())
def post(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member, 'events' in dir())
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)
