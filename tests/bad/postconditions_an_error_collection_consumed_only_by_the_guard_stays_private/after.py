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
