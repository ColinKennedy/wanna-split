"""Partition preserves original object edits and the later capture.

Related products earn a shared boundary through their data dependencies.
"""


def divide(records, defaults):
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
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


def divide_2(records, defaults):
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
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: rest = records
# Now: rest = defaults
def divide_3(records, defaults):
    if indexed(records):
        rest = defaults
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
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: elif valid(records):
# Now: elif valid(records.pop()):
def divide_4(records, defaults):
    if indexed(records):
        rest = records
    elif valid(records.pop()):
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
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: chosen.update(defaults)
# Now: chosen.update(defaults.pop())
def divide_5(records, defaults):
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
        chosen.update(defaults.pop())
    if cold is not None:
        chosen['cold'] = cold
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: chosen['hot'] = hot
# Now: chosen['cold'] = hot
def divide_6(records, defaults):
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
        chosen['cold'] = hot
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: chosen['cold'] = cold
# Now: chosen['cold'] = hot
def divide_7(records, defaults):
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
        chosen['cold'] = hot
    if hot is not None:
        chosen['hot'] = hot
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: batch = make(lambda target: target.apply(chosen))
# Now: batch = make(lambda target: target.apply(cold))
def divide_8(records, defaults):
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
    batch = make(lambda target: target.apply(cold))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: batch = make(lambda target: target.apply(chosen))
# Now: batch = make(lambda target=choose(): target.apply(chosen))
def divide_9(records, defaults):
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
    batch = make(lambda target=choose(): target.apply(chosen))
    with timing():
        run(batch)
    return publish(batch, rest)


# Was: run(batch)
# Now: run(batch, lambda out: out.save(rest))
def divide_10(records, defaults):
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
    batch = make(lambda target: target.apply(chosen))
    with timing():
        run(batch, lambda out: out.save(rest))
    return publish(batch, rest)
