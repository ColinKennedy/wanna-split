"""Both arms only fill the same mapping keys.

``Was`` compares with ``chain`` in
bad/callable_configure_a_selected_callable_without_moving_the_closures.
"""


# Was: start = describe(parts[0]).input()
# Now: start = describe((saved := parts[0])).input()
def chain(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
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
        start = describe((saved := parts[0])).input()
        if start:
            invoke.details['input'] = start
        final = parts[-1]
        if LEGACY and isinstance(final, Wrapper):
            final = final.child
        end = describe(final).output()
        if end:
            invoke.details['output'] = end
