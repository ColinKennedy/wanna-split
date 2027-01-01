"""Keep unrelated work and escaping or replaced bindings out of mapping updates.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``connect`` in
bad/mutation_move_validation_and_rewrites_instead_of_just_the_error_text.
"""


# Was: settings[field] = entry.hex()
# Now: settings[field] = default()
def connect(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = default()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: settings[field] = entry.hex()
# Now: settings[field] = convert(entry, defaults.pop())
def connect_2(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = convert(entry, defaults.pop())
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: raise LookupError(field)
# Now: raise LookupError(field, errors.pop())
def connect_3(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field, errors.pop())
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: settings[field] = entry.hex()
# Now: registry[field] = entry.hex()
def connect_4(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                registry[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: token = settings.pop('token')
# Now: token = settings.pop('port')
def connect_5(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('port')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: settings['header'] = encode(token)
# Now: settings['header'] = encode(field)
def connect_6(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(field)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Was: settings['header'] = encode(token)
# Now: settings['header'] = encode(token, keys.popitem())
def connect_7(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token, keys.popitem())
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: audit()
def connect_8(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            audit()
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: settings = settings.copy()
def connect_9(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            settings = settings.copy()
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: alias = settings
def connect_10(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            alias = settings
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: del settings['auth']
def connect_11(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            del settings['auth']
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: report(detail)
def connect_12(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    report(detail)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# Now: report(types)
def connect_13(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                wanted = types[field].__name__
                actual = type(entry).__name__
                detail = f'{field}: {wanted} != {actual}'
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    report(types)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)
