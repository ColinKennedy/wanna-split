"""A forwarded or overwritten result does not have two consumers.

A branch can choose a private ingredient for a result the caller reuses.

``Was`` compares with ``notify`` in
bad/choice_an_intervening_constructor_stays_between_the_two_lookups.
"""


# Was: details = [caption, describe(problems)]
# Now: details = [prefix, caption, describe(problems)]
def notify(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [prefix, caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]
