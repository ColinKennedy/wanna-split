"""Compare derived collections for one pair without moving the append.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``index`` in
bad/scans_compare_derived_collections_for_one_pair_without_moving_the_append.
"""


# Was: if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: if ({k.code for k in prior.keys} == {k.code for k in candidate.keys if at}
# Now: and {v.id for v in prior.tags} == {v.id for v in db.tags if at}
def index(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys if at}
                and {v.id for v in prior.tags} == {v.id for v in db.tags if at}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)
