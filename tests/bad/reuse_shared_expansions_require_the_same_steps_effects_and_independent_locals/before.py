"""Shared expansions require the same steps effects and independent locals.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``compose`` in
good/reuse_shared_expansions_require_the_same_steps_effects_and_independent_locals.py.
"""


# Was: words = [word.lower() for word in entry.split(',') if word]
# Was: audit(values)
# Now: words = [word.lower() for word in entry.split(':') if word]
def compose(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(':') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


# Was: raise ValueError('missing', entry)
# Was: audit(values)
# Now: raise ValueError('incomplete', entry)
def compose_2(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('incomplete', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


# Was: if not values:
# Was: audit(values)
# Now: if not key:
def compose_3(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not key:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


# Was: audit(values)
# Was: trailers = buckets()
# Now: trailers = headers
def compose_4(fields):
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
    return send(headers, trailers)


def compose_5(fields):
    headers = buckets()
    for entry in [clean(row, fields.head) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row, fields.head) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


def compose_6(fields):
    headers = buckets()
    for entry in [clean(row.pop()) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row.pop()) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


def compose_7(fields):
    headers = buckets()
    for entry in [clean((last := row)) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean((last := row)) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


def compose_8(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].pop(values)
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].pop(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


def compose_9(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values.pop())
    headers = list(headers.items())
    trailers = buckets()
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values.pop())
    trailers = list(trailers.items())
    return send(headers, trailers)


# Was: audit(values)
# Now: audit(values)
# Now: audit(values)
def compose_10(fields):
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
    return send(headers, trailers)
