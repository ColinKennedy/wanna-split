"""An intervening constructor stays between the two lookups.

A branch can choose a private ingredient for a result the caller reuses.

It is unsafe to assume the call is pure or cannot raise. A single-location
result must never jump across it or swallow it.
"""


def notify(problems, target):
    if not problems:
        return []
    caption = _lines_13_17(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# WS201
def _lines_13_17(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    return caption


# Was: code = make_code()
# Now: code = build(target)
def notify_2(problems, target):
    if not problems:
        return []
    caption = _lines_31_35(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = build(target)
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# WS201
def _lines_31_35(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    return caption


# Was: code = make_code()
# Now: code = maybe_raise()
def notify_3(problems, target):
    if not problems:
        return []
    caption = _lines_49_53(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = maybe_raise()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# WS201
def _lines_49_53(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    return caption
