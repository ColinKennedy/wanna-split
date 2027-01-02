"""Keep unrelated work and escaping or replaced bindings out of mapping updates.

Mutations belong to one operation only when its inputs and effects stay
visible.

``Was`` compares with ``connect`` in
bad/mutation_move_validation_and_rewrites_instead_of_just_the_error_text.
"""


# Was: settings[field] = entry.hex()
# Now: registry[field] = entry.hex()
def connect(address, **settings):
    if settings:
        _lines_15_25(settings)
        if 'token' in settings:
            token = settings.pop('token')
            settings['header'] = encode(token)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS208
def _lines_15_25(settings):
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
