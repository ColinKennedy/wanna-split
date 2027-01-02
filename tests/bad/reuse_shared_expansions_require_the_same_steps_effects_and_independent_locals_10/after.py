"""Shared expansions require the same steps effects and independent locals.

The same terminal computation can be named once and called in two places.

``Was`` compares with ``compose`` in
good/reuse_shared_expansions_require_the_same_steps_effects_and_independent_locals_11.py.
"""


# Was: audit(values)
# Now: audit(values)
# Now: audit(values)
def compose(fields):
    headers = _lines_14_23(fields)
    trailers = _lines_24_33(fields)
    return send(headers, trailers)


# WS201
def _lines_14_23(fields):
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
def _lines_24_33(fields):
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
