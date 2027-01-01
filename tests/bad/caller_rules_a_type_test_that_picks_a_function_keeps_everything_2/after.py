"""A type test that picks a function keeps everything.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.

``Was`` compares with ``chain`` in
bad/caller_rules_a_type_test_that_picks_a_function_keeps_everything.
"""


# Was: wrapped = any(part.is_wrapper for part in parts)
# Now: wrapped = any(isinstance(part, Wrapper) for part in parts)
def chain(*parts):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    wrapped = any(isinstance(part, Wrapper) for part in parts)
    if wrapped:
        def invoke(value, context):
            return apply(parts, value, context)
    else:
        def invoke(value):
            return apply(parts, value)
    names = _lines_30_35(parts)
    register(invoke, names)
    return invoke


# WS201
def _lines_30_35(parts):
    names = []
    for part in parts:
        label = part.label.strip()
        title = label.title()
        if title:
            names.append(title)
    return names
