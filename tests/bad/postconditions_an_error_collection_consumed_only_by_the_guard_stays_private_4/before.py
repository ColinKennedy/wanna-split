"""An error collection consumed only by the guard stays private.

A required result of a scan can own its failure path.

``Was`` compares with ``schedule`` in
bad/postconditions_an_error_collection_consumed_only_by_the_guard_stays_private.
"""


# Now: if not valid:
# Now: raise EmptyBatch()
def schedule(entries):
    valid = []
    rejected = []
    for entry in entries:
        job = decode(entry)
        if job.ready:
            valid.append(job)
        else:
            rejected.append(entry.id)
    if rejected:
        raise InvalidBatch(sorted(rejected))
    if not valid:
        raise EmptyBatch()
    return submit(valid)
