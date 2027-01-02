"""Keep partial values visible to exception handlers.

Resolve one provisional value without hiding the caller's use of the request.

If canonical raises, report still observes the provisional key.
"""


def write(request, fallback):
    try:
        key = request
        if not key:
            key = fallback()
        if not key:
            raise ValueError()
        key = canonical(key)
        publish(key)
    except ValueError:
        report(key)
