"""A forwarded or overwritten result does not have two consumers.

A branch can choose a private ingredient for a result the caller reuses.

``Was`` compares with ``notify`` in
bad/choice_an_intervening_constructor_stays_between_the_two_lookups.
"""


# Was: caption = prefix + ' rejected'
# Now: caption = prefix
def notify(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Now: caption = fallback()
def notify_2(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    caption = fallback()
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Now: del caption
# Now: caption = fallback()
def notify_3(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    del caption
    caption = fallback()
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Was: caption = prefix + ' rejected'
# Now: caption = display(problems)
def notify_4(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    caption = display(problems)
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Was: details = [caption, describe(problems)]
# Now: details = [prefix, caption, describe(problems)]
def notify_5(problems, target):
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


# Was: else:
# Now: elif problems:
def notify_6(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    elif problems:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Now: announce()
def notify_7(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
        announce()
    else:
        prefix = 'Several items were'
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]


# Now: audit()
def notify_8(problems, target):
    if not problems:
        return []
    if len(problems) == 1:
        prefix = 'An item was'
    else:
        prefix = 'Several items were'
    audit()
    caption = prefix + ' rejected'
    details = [caption, describe(problems)]
    number = find_row(target.path)
    code = make_code()
    text = get_line(target.path, number)
    location = locate(target.path, number, text)
    return [make_message(caption, details, location, code)]
