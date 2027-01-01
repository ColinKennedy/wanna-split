"""A default stays with its result even if the branches always replace it.

Check the split planner without calling a model.
"""


def matches(source):
    supplied = ''
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return verify(supplied)


# Was: supplied = ''
# Now: supplied = unrelated()
def matches_2(source):
    supplied = unrelated()
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return verify(supplied)
