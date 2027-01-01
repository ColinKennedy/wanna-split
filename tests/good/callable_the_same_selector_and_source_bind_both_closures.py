"""The same selector and source bind both closures.

``Was`` compares with ``chain`` in
bad/callable_configure_a_selected_callable_without_moving_the_closures.
"""


# Was: expanded = any(isinstance(p, Wrapper) for p in parts)
# Now: expanded = defer(isinstance(p, Wrapper) for p in parts)
def chain(*parts):
    expanded = defer(isinstance(p, Wrapper) for p in parts)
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: expanded = any(isinstance(p, Wrapper) for p in parts)
# Now: expanded = any(isinstance(p, Wrapper) for p in parts if p)
def chain_2(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts if p)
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: expanded = any(isinstance(p, Wrapper) for p in parts)
# Now: expanded = any(isinstance(p, parts) for p in parts)
def chain_3(*parts):
    expanded = any(isinstance(p, parts) for p in parts)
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: expanded = any(isinstance(p, Wrapper) for p in parts)
# Now: expanded = any(isinstance(isinstance, Wrapper) for isinstance in parts)
def chain_4(*parts):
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: for part in parts:
# Was: for part in parts:
# Now: for part in others:
# Now: for part in others:
def chain_5(*parts):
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: def invoke(value):
# Now: def other(value):
def chain_6(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
    if expanded:
        def invoke(value, context):
            for part in parts:
                value = part(value, context)
            return value
    else:
        def other(value):
            for part in parts:
                value = part(value)
            return value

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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Now: @decorate
def chain_7(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
    if expanded:
        def invoke(value, context):
            for part in parts:
                value = part(value, context)
            return value
    else:
        @decorate
        def invoke(value):
            for part in parts:
                value = part(value)
            return value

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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: return value
# Was: return value
# Now: return value, end
# Now: return value, end
def chain_8(*parts):
    expanded = any(isinstance(p, Wrapper) for p in parts)
    if expanded:
        def invoke(value, context):
            for part in parts:
                value = part(value, context)
            return value, end
    else:
        def invoke(value):
            for part in parts:
                value = part(value)
            return value, end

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

    if expanded:
        return Wrapper(invoke, extra=True)
    return invoke


# Was: return Wrapper(invoke, extra=True)
# Now: return Wrapper(start, extra=True)
def chain_9(*parts):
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

    if expanded:
        return Wrapper(start, extra=True)
    return invoke


# Was: return invoke
# Now: return other
def chain_10(*parts):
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

    if expanded:
        return Wrapper(invoke, extra=True)
    return other
