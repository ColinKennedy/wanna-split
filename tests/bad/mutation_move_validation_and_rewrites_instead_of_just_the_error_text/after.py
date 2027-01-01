"""Move validation and rewrites instead of just the error text.

Mutations belong to one operation only when its inputs and effects stay
visible.
"""


def connect(address, **settings):
    if settings:
        _lines_10_23(settings)
    if local(address):
        return pipe(address, **settings)
    return remote(address, **settings)


# WS209, changes settings
def _lines_10_23(settings):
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
