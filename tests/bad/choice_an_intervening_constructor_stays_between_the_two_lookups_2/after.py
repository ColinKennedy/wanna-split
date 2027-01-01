"""An intervening constructor stays between the two lookups.

A branch can choose a private ingredient for a result the caller reuses.

It is unsafe to assume the call is pure or cannot raise. A single-location
result must never jump across it or swallow it.

``Was`` compares with ``notify`` in
bad/choice_an_intervening_constructor_stays_between_the_two_lookups.
"""


# Was: code = make_code()
# Now: code = build(target)
def notify(problems, target):
    if not problems:
        return []
    caption = _lines_18_22(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = build(target)
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# WS201
def _lines_18_22(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    return caption
