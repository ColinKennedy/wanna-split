"""Collect the selected keys after projecting and aggregating all rows.

A named stage can hide an eager intermediate list that has no binding.
"""


def schedule(batch, worker):
    queues = _lines_8_9(batch)
    if not queues:
        return []
    return worker.start(queues)


# WS201
def _lines_8_9(batch):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    return queues


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: totals = summarize([job[1] for job in batch.jobs or []])
# Now: queues = tuple(queue for queue, load in totals.entries() if load >= 8)
def schedule_2(batch, worker):
    queues = _lines_20_21(batch)
    if not queues:
        return []
    return worker.start(queues)


# WS201
def _lines_20_21(batch):
    totals = summarize([job[1] for job in batch.jobs or []])
    queues = tuple(queue for queue, load in totals.entries() if load >= 8)
    return queues
