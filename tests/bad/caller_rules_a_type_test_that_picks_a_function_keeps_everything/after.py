"""A type test that picks a function keeps everything.

Lines that a caller should show, although a helper could hold them.  Each test
changes one detail of a range that is suggested, so only one rule can be the
reason for the silence about the other one.
"""


def chain(*parts):
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    prepare()
    wrapped = any(part.is_wrapper for part in parts)
    if wrapped:
        def invoke(value, context):
            return apply(parts, value, context)
    else:
        def invoke(value):
            return apply(parts, value)
    names = _lines_25_30(parts)
    register(invoke, names)
    return invoke


# WS201
def _lines_25_30(parts):
    names = []
    for part in parts:
        label = part.label.strip()
        title = label.title()
        if title:
            names.append(title)
    return names
