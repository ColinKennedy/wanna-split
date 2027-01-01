"""The same selector and source bind both closures.

``Was`` compares with ``chain`` in
bad/callable_configure_a_selected_callable_without_moving_the_closures.
"""


# Was: expanded = any(isinstance(p, Wrapper) for p in parts)
# Now: expanded = any(isinstance(isinstance, Wrapper) for isinstance in parts)
def chain(*parts):
    expanded = any(isinstance(isinstance, Wrapper) for isinstance in parts)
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

    _lines_23_35(invoke, parts)

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# WS209, changes invoke
def _lines_23_35(invoke, parts):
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
