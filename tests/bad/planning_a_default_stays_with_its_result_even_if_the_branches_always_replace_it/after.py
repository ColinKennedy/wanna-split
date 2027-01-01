"""A default stays with its result even if the branches always replace it.

Check the split planner without calling a model.
"""


def matches(source):
    supplied = _lines_8_14(source)
    return verify(supplied)


# WS201
def _lines_8_14(source):
    supplied = ''
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return supplied


# Was: supplied = ''
# Now: supplied = unrelated()
def matches_2(source):
    supplied = unrelated()
    supplied = _lines_22_27(source)
    return verify(supplied)


# WS201
def _lines_22_27(source):
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return supplied
