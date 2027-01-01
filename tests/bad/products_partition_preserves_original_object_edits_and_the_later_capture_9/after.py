"""Partition preserves original object edits and the later capture.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``divide`` in
bad/products_partition_preserves_original_object_edits_and_the_later_capture.
"""


# Was: batch = make(lambda target: target.apply(chosen))
# Now: batch = make(lambda target=choose(): target.apply(chosen))
def divide(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_19_28(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_19_28(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target=choose(): target.apply(chosen))
    return batch
