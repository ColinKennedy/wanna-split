"""An error collection consumed only by the guard stays private.

A required result of a scan can own its failure path.
"""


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
    return submit(valid)


# Was: return submit(valid)
# Now: return submit(valid, rejected)
def schedule_2(entries):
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
    return submit(valid, rejected)


# Was: return submit(valid)
# Now: return valid
def schedule_3(entries):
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
    return valid


# Now: if not valid:
# Now: raise EmptyBatch()
def schedule_4(entries):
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
