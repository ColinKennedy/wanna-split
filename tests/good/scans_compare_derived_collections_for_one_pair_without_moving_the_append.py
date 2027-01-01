"""Compare derived collections for one pair without moving the append.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``index`` in
bad/scans_compare_derived_collections_for_one_pair_without_moving_the_append.
"""


# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: and {v.id for v in prior.tags} == {v.id for v in at.tags}
def index(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in at.tags}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)


# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: and {v.id for v in prior.tags} == {v.id for v in candidate.tags.pop()}
def index_2(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags.pop()}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)


# Was: raise Conflict(at)
# Now: raise Conflict(at.pop())
def index_3(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
                and prior.rank == candidate.rank):
            raise Conflict(at.pop())
    db.entries.append(candidate)


# Was: if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: if ({k.code for k in prior.keys} == {k.code for k in candidate.keys if at}
# Now: and {v.id for v in prior.tags} == {v.id for v in db.tags if at}
def index_4(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys if at}
                and {v.id for v in prior.tags} == {v.id for v in db.tags if at}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)


# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: and prior.tags == {v.id for v in candidate.tags}
def index_5(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and prior.tags == {v.id for v in candidate.tags}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)


# Was: raise Conflict(at)
# Now: continue
def index_6(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
                and prior.rank == candidate.rank):
            continue
    db.entries.append(candidate)


# Was: db.entries.append(candidate)
# Now: db.entries.append(prior)
def index_7(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(prior)
