"""A dispatch loop cannot hide a deletion or clear another binding.

Check the boundary between preparing records and dispatching batches.

``Was`` compares with ``publish`` in
bad/delivery_keep_a_private_exception_with_the_delivery_loop.
"""


# Was: def publish(records, destination):
# Was: return len(records)
# Now: def publish(records, destination, error):
# Now: return error
def publish_6(records, destination, error):
    if not records:
        return 0
    for item in records:
        payload = encode(item)
        try:
            send(destination, payload)
        except OSError as error:
            warn(item, error)
    return error
