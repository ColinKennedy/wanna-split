"""Partition preserves original object edits and the later capture.

Related products earn a shared boundary through their data dependencies.
"""


def divide(records, defaults):
    rest, chosen = _lines_8_22(defaults, records)
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# WS209, changes records
def _lines_8_22(defaults, records):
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
    return (rest, chosen)


def divide_2(records, defaults):
    rest, chosen = _lines_30_39(defaults, records)
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# WS209, changes records
def _lines_30_39(defaults, records):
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


# Was: rest = records
# Now: rest = defaults
def divide_3(records, defaults):
    if indexed(records):
        rest = defaults
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_55_64(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_55_64(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch


# Was: elif valid(records):
# Now: elif valid(records.pop()):
def divide_4(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records.pop()):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_79_88(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_79_88(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch


# Was: chosen.update(defaults)
# Now: chosen.update(defaults.pop())
def divide_5(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_103_112(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_103_112(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults.pop())
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch


# Was: chosen['hot'] = hot
# Now: chosen['cold'] = hot
def divide_6(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_127_136(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_127_136(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['cold'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch


# Was: chosen['cold'] = cold
# Now: chosen['cold'] = hot
def divide_7(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_151_160(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_151_160(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = hot
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch


# Was: batch = make(lambda target: target.apply(chosen))
# Now: batch = make(lambda target: target.apply(cold))
def divide_8(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_175_186(defaults, rest)
    return publish(batch, rest)


# WS201
def _lines_175_186(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(cold))
    with timing():
        run(batch)
    return batch


# Was: batch = make(lambda target: target.apply(chosen))
# Now: batch = make(lambda target=choose(): target.apply(chosen))
def divide_9(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_199_208(defaults, rest)
    with timing():
        run(batch)
    return publish(batch, rest)


# WS201
def _lines_199_208(defaults, rest):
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


# Was: run(batch)
# Now: run(batch, lambda out: out.save(rest))
def divide_10(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records):
        rest = {k: resolve(k) for k in records}
    else:
        raise Invalid()
    batch = _lines_223_232(defaults, rest)
    with timing():
        run(batch, lambda out: out.save(rest))
    return publish(batch, rest)


# WS201
def _lines_223_232(defaults, rest):
    cold = rest.pop('cold', None)
    hot = rest.pop('hot', None)
    chosen = {}
    if defaults is not None:
        chosen.update(defaults)
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    return batch
