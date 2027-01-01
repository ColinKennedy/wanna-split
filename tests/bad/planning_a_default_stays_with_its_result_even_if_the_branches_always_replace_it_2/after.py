"""A default stays with its result even if the branches always replace it.

Check the split planner without calling a model.

``Was`` compares with ``matches`` in
bad/planning_a_default_stays_with_its_result_even_if_the_branches_always_replace_it.
"""


# Was: supplied = ''
# Now: supplied = unrelated()
def matches(source):
    supplied = unrelated()
    supplied = _lines_14_19(source)
    return verify(supplied)


# WS201
def _lines_14_19(source):
    primary = source.headers.get('token', '')
    if primary:
        supplied = primary.strip()
    else:
        query = parse(source.query)
        supplied = query.get('token', '')
    return supplied
