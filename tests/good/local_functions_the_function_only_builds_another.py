"""The function only builds another.

It is already the helper that a split would create.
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
    return invoke
