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
