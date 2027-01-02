"""A second loop should not need a detail of the first to finish the object.

A useful helper leaves another meaningful step in its caller.
"""


def colors(dark):
    palette = Palette()
    if dark:
        base, text, muted = 'black', 'white', 'gray'
    else:
        base, text, muted = 'white', 'black', 'silver'
    for role, color in (('base', base), ('text', text)):
        palette.set(role, Color(color))
    for role in ('text', 'button'):
        palette.set('disabled', role, Color(muted))
    return palette
