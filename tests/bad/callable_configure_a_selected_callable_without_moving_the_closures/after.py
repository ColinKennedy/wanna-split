"""Configure a selected callable without moving the closures."""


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

    _lines_17_29(invoke, parts)

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# WS209, changes invoke
def _lines_17_29(invoke, parts):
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


def chain_2(*parts):
    expanded = all(isinstance(p, Wrapper) for p in parts)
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

    _lines_49_61(invoke, parts)

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# WS209, changes invoke
def _lines_49_61(invoke, parts):
    if not parts:
        unknown = Marker('unknown')
        invoke.metadata.update({'input': unknown, 'output': unknown})
    else:
        start = describe(parts[0]).input()
        if start:
            invoke.metadata['input'] = start
        final = parts[-1]
        if LEGACY and isinstance(final, Wrapper):
            final = final.child
        end = describe(final).output()
        if end:
            invoke.metadata['output'] = end
