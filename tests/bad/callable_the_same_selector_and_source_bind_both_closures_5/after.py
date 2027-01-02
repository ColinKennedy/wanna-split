"""The same selector and source bind both closures.

``Was`` compares with ``chain`` in
bad/callable_configure_a_selected_callable_without_moving_the_closures.
"""


# Was: for part in parts:
# Was: for part in parts:
# Now: for part in others:
# Now: for part in others:
def chain(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
    if expanded:
        def invoke(value, context):
            for part in others:
                value = part(value, context)
            return value
    else:
        def invoke(value):
            for part in others:
                value = part(value)
            return value

    _lines_25_37(invoke, parts)

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# WS209, changes invoke
def _lines_25_37(invoke, parts):
    if not parts:
        unknown = Marker('unknown')
        invoke.details.update({'input': unknown, 'output': unknown})
    else:
        start = describe(parts[0]).input()
        if start:
            invoke.details['input'] = start
        final = parts[-1]
        if LEGACY and isinstance(final, Wrapper):
            final = final.child
        end = describe(final).output()
        if end:
            invoke.details['output'] = end
