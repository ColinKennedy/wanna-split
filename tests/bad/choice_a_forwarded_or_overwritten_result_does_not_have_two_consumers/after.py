"""A forwarded or overwritten result does not have two consumers.

A branch can choose a private ingredient for a result the caller reuses.

``Was`` compares with ``notify`` in
bad/choice_an_intervening_constructor_stays_between_the_two_lookups.
"""


# Was: return [make_message(caption, details, location, code)]
# Now: return [make_message(details, location, code)]
def notify(problems, target):
    if not problems:
        return []
    details = _lines_15_20(problems)
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(details, location, code)]


# WS201
def _lines_15_20(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    return details
