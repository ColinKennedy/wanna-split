"""Keep partial values visible to exception handlers.

Resolve one provisional value without hiding the caller's use of the request.

If canonical raises, report still observes the provisional key.

``Was`` compares with ``write`` in
good/resolution_keep_partial_values_visible_to_exception_handlers.py.
"""


# Was: except ValueError:
# Now: finally:
def write(request, fallback):
    try:
        key = request
        if not key:
            key = fallback()
        if not key:
            raise ValueError()
        key = canonical(key)
        publish(key)
    finally:
        report(key)
