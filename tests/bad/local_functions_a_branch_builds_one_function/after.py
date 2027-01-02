"""A branch builds one function.

The decision and both versions of the function belong together. The caller only
needs the function.
"""


def chain(parts):
    invoke = _lines_9_19(parts)
    invoke.label = parts[0].label.strip()
    invoke.size = len(parts)
    register(invoke)
    log(invoke.label)
    return invoke


# WS212
def _lines_9_19(parts):
    expanded = all(isinstance(part, Wrapper) for part in parts)
    if expanded:
        def invoke(value, context):
            for part in parts:
                value = part(value, context)
            return value
    else:
        def invoke(value):
            for part in parts:
                value = part(value)
            return value
    return invoke
