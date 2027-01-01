"""Shared expansions require the same steps effects and independent locals.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``compose`` in
good/reuse_shared_expansions_require_the_same_steps_effects_and_independent_locals.py.
"""


# Was: words = [word.lower() for word in entry.split(',') if word]
# Was: audit(values)
# Now: words = [word.lower() for word in entry.split(':') if word]
def compose(fields):
    headers = _lines_14_22(fields)
    trailers = _lines_23_31(fields)
    return send(headers, trailers)


# WS201
def _lines_14_22(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(':') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_23_31(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


# Was: raise ValueError('missing', entry)
# Was: audit(values)
# Now: raise ValueError('incomplete', entry)
def compose_2(fields):
    headers = _lines_39_47(fields)
    trailers = _lines_48_56(fields)
    return send(headers, trailers)


# WS201
def _lines_39_47(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('incomplete', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_48_56(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


# Was: if not values:
# Was: audit(values)
# Now: if not key:
def compose_3(fields):
    headers = _lines_64_72(fields)
    trailers = _lines_73_81(fields)
    return send(headers, trailers)


# WS201
def _lines_64_72(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not key:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_73_81(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


# Was: audit(values)
# Was: trailers = buckets()
# Now: trailers = headers
def compose_4(fields):
    headers, trailers = _lines_89_106(fields)
    return send(headers, trailers)


# WS213
def _lines_89_106(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = headers
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return (headers, trailers)


def compose_5(fields):
    headers = _lines_111_119(fields)
    trailers = _lines_120_128(fields)
    return send(headers, trailers)


# WS201
def _lines_111_119(fields):
    headers = buckets()
    for entry in [clean(row, fields.head) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_120_128(fields):
    trailers = buckets()
    for entry in [clean(row, fields.head) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


def compose_6(fields):
    headers = _lines_133_141(fields)
    trailers = _lines_142_150(fields)
    return send(headers, trailers)


# WS201
def _lines_133_141(fields):
    headers = buckets()
    for entry in [clean(row.pop()) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_142_150(fields):
    trailers = buckets()
    for entry in [clean(row.pop()) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


def compose_7(fields):
    headers = _lines_155_163(fields)
    trailers = _lines_164_172(fields)
    return send(headers, trailers)


# WS201
def _lines_155_163(fields):
    headers = buckets()
    for entry in [clean((last := row)) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_164_172(fields):
    trailers = buckets()
    for entry in [clean((last := row)) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers


def compose_8(fields):
    headers = _lines_177_185(fields)
    trailers = _lines_186_194(fields)
    return send(headers, trailers)


# WS201
def _lines_177_185(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].pop(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_186_194(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].pop(values)
    trailers = list(trailers.items())
    return trailers


def compose_9(fields):
    headers = _lines_199_207(fields)
    trailers = _lines_208_216(fields)
    return send(headers, trailers)


# WS201
def _lines_199_207(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values.pop())
    headers = list(headers.items())
    return headers


# WS201
def _lines_208_216(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values.pop())
    trailers = list(trailers.items())
    return trailers


# Was: audit(values)
# Now: audit(values)
# Now: audit(values)
def compose_10(fields):
    headers = _lines_224_233(fields)
    trailers = _lines_234_243(fields)
    return send(headers, trailers)


# WS201
def _lines_224_233(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        audit(values)
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    return headers


# WS201
def _lines_234_243(fields):
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        audit(values)
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return trailers
