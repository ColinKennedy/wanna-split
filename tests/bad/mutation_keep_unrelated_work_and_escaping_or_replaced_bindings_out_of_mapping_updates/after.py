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
                detail = _lines_20_22(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = default()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_20_22(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Was: settings[field] = entry.hex()
# Now: settings[field] = convert(entry, defaults.pop())
def connect_2(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_43_45(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = convert(entry, defaults.pop())
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_43_45(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Was: raise LookupError(field)
# Now: raise LookupError(field, errors.pop())
def connect_3(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field, errors.pop())
            if not isinstance(entry, types[field]):
                detail = _lines_66_68(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_66_68(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Was: settings[field] = entry.hex()
# Now: registry[field] = entry.hex()
def connect_4(address, **settings):
    if settings:
        _lines_84_94(settings)
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS208
def _lines_84_94(settings):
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


# Was: token = settings.pop('token')
# Now: token = settings.pop('port')
def connect_5(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_112_114(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('port')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_112_114(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Was: settings['header'] = encode(token)
# Now: settings['header'] = encode(field)
def connect_6(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_135_137(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(field)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_135_137(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Was: settings['header'] = encode(token)
# Now: settings['header'] = encode(token, keys.popitem())
def connect_7(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_158_160(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token, keys.popitem())
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_158_160(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Now: audit()
def connect_8(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_180_182(entry, field, types)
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


# WS201
def _lines_180_182(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Now: settings = settings.copy()
def connect_9(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_203_205(entry, field, types)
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


# WS201
def _lines_203_205(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Now: alias = settings
def connect_10(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_226_228(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        _lines_232_235(settings)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_226_228(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# WS209
def _lines_232_235(settings):
    if 'token' in settings:
        alias = settings
        token = settings.pop('token')
        settings['header'] = encode(token)


# Now: del settings['auth']
def connect_11(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_249_251(entry, field, types)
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


# WS201
def _lines_249_251(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Now: report(detail)
def connect_12(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_272_274(entry, field, types)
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


# WS201
def _lines_272_274(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# Now: report(types)
def connect_13(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_295_297(entry, field, types)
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


# WS201
def _lines_295_297(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail
