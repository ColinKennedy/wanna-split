"""Partition preserves original object edits and the later capture.

Related products earn a shared boundary through their data dependencies.
"""


def divide(records, defaults):
    rest, chosen = _lines_8_17(defaults, records)
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# WS209, changes records
def _lines_8_17(defaults, records):
    rest = records
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    return (rest, chosen)
