"""Keep unrelated work and escaping or replaced bindings out of mapping updates.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``connect`` in
bad/mutation_move_validation_and_rewrites_instead_of_just_the_error_text.
"""


# Now: alias = settings
def connect(address, **settings):
    if settings:
        types = {'port': int, 'token': bytes}
        for field, entry in settings.items():
            if field not in types:
                raise LookupError(field)
            if not isinstance(entry, types[field]):
                detail = _lines_19_21(entry, field, types)
                raise ValueError(detail)
            if isinstance(entry, bytes):
                settings[field] = entry.hex()
        _lines_25_28(settings)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS201
def _lines_19_21(entry, field, types):
    wanted = types[field].__name__
    actual = type(entry).__name__
    detail = f'{field}: {wanted} != {actual}'
    return detail


# WS209
def _lines_25_28(settings):
    if 'token' in settings:
        alias = settings
        token = settings.pop('token')
        settings['header'] = encode(token)
