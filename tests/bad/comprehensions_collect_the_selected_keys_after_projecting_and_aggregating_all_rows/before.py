"""Collect the selected keys after projecting and aggregating all rows.

A named stage can hide an eager intermediate list that has no binding.
"""


def schedule(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: totals = summarize([job[1] for job in batch.jobs or []])
# Now: queues = tuple(queue for queue, load in totals.entries() if load >= 8)
def schedule_2(batch, worker):
    totals = summarize([job[1] for job in batch.jobs or []])
    queues = tuple(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)
