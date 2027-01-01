"""Finish a choice before its result is used in two statements.

A branch can choose a private ingredient for a result the caller reuses.
"""


def notify(problems, target):
    if not problems:
        return []
    caption = _lines_10_14(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# WS201
def _lines_10_14(problems):
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    return caption
