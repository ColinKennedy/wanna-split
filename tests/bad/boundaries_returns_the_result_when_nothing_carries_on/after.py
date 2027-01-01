"""Returns the result when nothing carries on.

Check the candidate boundaries before the planner ranks or rejects them.
"""


def f(items, is_short, suffix):
    if is_short:
        return _lines_9_12(items, suffix)

    show('This one takes a while', len(items), 'items to go')
    return [item.describe(suffix, 'in', 'full') for item in items]


def _lines_9_12(items, suffix):
    names = [item.name.strip().lower() for item in items if item.is_ready]  # split
    if not names:
        raise ValueError('There are no names')
    return suffix.join(names).title()  # split
