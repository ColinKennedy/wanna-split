"""A search must find an item or raise before producing the value.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``post`` in
bad/scans_a_search_must_find_an_item_or_raise_before_producing_the_value.
"""


# Was: mailbox = address(team, member)
# Now: mailbox = address(team, identifier)
def post(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, identifier)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# Was: mailbox = address(team, member)
# Now: mailbox = team.pop(member)
def post_2(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = team.pop(member)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# Was: mailbox = address(team, member)
# Now: mailbox = address(team, member, 'events' in dir())
def post_3(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member, 'events' in dir())
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# Was: if member.handle == identifier:
# Now: if member.handle == identifier.pop():
def post_4(team, identifier, events):
    for member in team.members():
        if member.handle == identifier.pop():
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# Was: raise LookupError(identifier)
# Now: pass
def post_5(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        pass
    mailbox = address(team, member)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent)


# Was: return notify(mailbox, urgent)
# Now: return notify(mailbox, urgent, member)
def post_6(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    urgent = any(event.severity == 5 for event in events.pending())
    return notify(mailbox, urgent, member)


# Was: urgent = any(event.severity == 5 for event in events.pending())
# Now: urgent = any(event.severity == 5 for event in (fetch(k) for k in events))
def post_7(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    urgent = any(event.severity == 5 for event in (fetch(k) for k in events))
    return notify(mailbox, urgent)


# Was: urgent = any(event.severity == 5 for event in events.pending())
# Now: urgent = any(event.severity == identifier for event in events.pending())
def post_8(team, identifier, events):
    for member in team.members():
        if member.handle == identifier:
            break
    else:
        raise LookupError(identifier)
    mailbox = address(team, member)
    urgent = any(event.severity == identifier for event in events.pending())
    return notify(mailbox, urgent)
