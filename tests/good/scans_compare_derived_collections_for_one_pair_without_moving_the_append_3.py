"""Compare derived collections for one pair without moving the append.

Complete scans can hide local decisions while leaving the caller's next step
visible.

``Was`` compares with ``index`` in
bad/scans_compare_derived_collections_for_one_pair_without_moving_the_append.
"""


# Was: and {v.id for v in prior.tags} == {v.id for v in candidate.tags}
# Now: and {v.id for v in prior.tags} == {v.id for v in candidate.tags.pop()}
def index(db, candidate, at):
    if not db.ready:
        db.prepare()
    for prior in db.entries:
        if ({k.code for k in prior.keys} == {k.code for k in candidate.keys}
                and {v.id for v in prior.tags} == {v.id for v in candidate.tags.pop()}
                and prior.rank == candidate.rank):
            raise Conflict(at)
    db.entries.append(candidate)
