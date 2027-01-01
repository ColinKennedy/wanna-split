"""Shared expansions require the same steps effects and independent locals.

The same terminal computation can be named once and called in two places.
"""


# Was: for entry in [clean(row) for row in fields.head]:
# Was: audit(values)
# Now: for entry in [normalize(row) for row in fields.head]:
def compose(fields):
    headers = buckets()
    for entry in [normalize(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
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


# Was: words = [word.lower() for word in entry.split(',') if word]
# Was: audit(values)
# Now: words = [word.lower() for word in entry.split(',') if not word]
def compose_2(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if not word]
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


# Was: audit(values)
# Was: headers[key].update(values)
# Now: headers[key].extend(values)
def compose_3(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].extend(values)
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
# Was: headers = list(headers.items())
# Now: headers = tuple(headers.items())
def compose_4(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = tuple(headers.items())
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


# Was: for entry in [clean(row) for row in fields.head]:
# Was: audit(values)
# Now: for entry in [clean(row) for row in fetch(fields.head)]:
def compose_5(fields):
    headers = buckets()
    for entry in [clean(row) for row in fetch(fields.head)]:
        words = [word.lower() for word in entry.split(',') if word]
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


# Was: for entry in [clean(row) for row in fields.head]:
# Was: audit(values)
# Now: for entry in [clean(row) for row in fields.head or []]:
def compose_6(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head or []]:
        words = [word.lower() for word in entry.split(',') if word]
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


# Was: for entry in [clean(row) for row in fields.head]:
# Was: audit(values)
# Now: for entry in [clean(row, fields.head) for row in fields.head]:
def compose_7(fields):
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
    for entry in [clean(row) for row in fields.tail]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        trailers[key].update(values)
    trailers = list(trailers.items())
    return send(headers, trailers)


# Was: key = words[0]
# Was: audit(values)
# Now: key = words.pop()
def compose_8(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words.pop()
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


def compose_9(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        audit(values)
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
# Was: return send(headers, trailers)
# Now: return send(headers, trailers, key)
def compose_10(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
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
    return send(headers, trailers, key)


# Was: audit(values)
# Was: trailers = buckets()
# Now: trailers = buckets(1)
def compose_11(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    trailers = buckets(1)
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
# Now: audit(key)
def compose_12(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
        key = words[0]
        values = words[1:]
        if not values:
            raise ValueError('missing', entry)
        headers[key].update(values)
    headers = list(headers.items())
    audit(key)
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
# Was: return send(headers, trailers)
# Now: return send(headers, trailers, lambda: entry)
def compose_13(fields):
    headers = buckets()
    for entry in [clean(row) for row in fields.head]:
        words = [word.lower() for word in entry.split(',') if word]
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
    return send(headers, trailers, lambda: entry)
