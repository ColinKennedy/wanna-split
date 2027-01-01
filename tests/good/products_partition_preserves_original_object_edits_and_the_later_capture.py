"""Partition preserves original object edits and the later capture.

Related products earn a shared boundary through their data dependencies.

``Was`` compares with ``divide`` in
bad/products_partition_preserves_original_object_edits_and_the_later_capture.
"""


# Was: cold = rest.pop('cold', None)
# Now: cold = records.pop('cold', None)
def divide(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    cold = records.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Now: audit(chosen)
def divide_2(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    audit(chosen)
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)
