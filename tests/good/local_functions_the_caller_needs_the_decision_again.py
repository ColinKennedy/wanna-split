"""The caller needs the decision again.

The helper would have to give back both the function and the decision.
"""


def chain(parts):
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
    invoke.label = parts[0].label.strip()
    invoke.size = len(parts)
    register(invoke)
    log(invoke.label)
    if expanded:
        return Wrapper(invoke)
    return invoke
