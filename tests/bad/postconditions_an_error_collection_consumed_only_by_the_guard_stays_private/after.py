"""An error collection consumed only by the guard stays private.

A required result of a scan can own its failure path.
"""


def schedule(entries):
    valid = _lines_8_17(entries)
    return submit(valid)


# WS202
def _lines_8_17(entries):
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


# Was: return submit(valid)
# Now: return submit(valid, rejected)
def schedule_2(entries):
    rejected, valid = _lines_24_31(entries)
    if rejected:
        raise InvalidBatch(sorted(rejected))
    return submit(valid, rejected)


# WS213
def _lines_24_31(entries):
    valid = []
    rejected = []
    for entry in entries:
        job = decode(entry)
        if job.ready:
            valid.append(job)
        else:
            rejected.append(entry.id)
    return (rejected, valid)


# Was: return submit(valid)
# Now: return valid
def schedule_3(entries):
    rejected, valid = _lines_40_47(entries)
    if rejected:
        raise InvalidBatch(sorted(rejected))
    return valid


# WS213
def _lines_40_47(entries):
    valid = []
    rejected = []
    for entry in entries:
        job = decode(entry)
        if job.ready:
            valid.append(job)
        else:
            rejected.append(entry.id)
    return (rejected, valid)


# Now: if not valid:
# Now: raise EmptyBatch()
def schedule_4(entries):
    rejected, valid = _lines_56_63(entries)
    if rejected:
        raise InvalidBatch(sorted(rejected))
    if not valid:
        raise EmptyBatch()
    return submit(valid)


# WS213
def _lines_56_63(entries):
    valid = []
    rejected = []
    for entry in entries:
        job = decode(entry)
        if job.ready:
            valid.append(job)
        else:
            rejected.append(entry.id)
    return (rejected, valid)
