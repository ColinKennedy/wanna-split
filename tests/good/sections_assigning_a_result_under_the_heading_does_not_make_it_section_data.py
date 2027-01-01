"""Assigning a result under the heading does not make it section data.

A caller can own a report without owning every formatting decision.
"""


def present(items, user):
    lines = []
    lines.append('Title')
    debug(lines)
    rows = visible(items)
    expires = None
    if rows:
        lines.append('Rows')
        expires = user.next_renewal
        for index, item in enumerate(rows):
            name = item.name
            lines.append(f'{index}: {name}')
    return publish(lines, expires)
