"""Two calls need a private aggregate and distinct selection and result fields.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``schedule`` in
bad/comprehensions_collect_the_selected_keys_after_projecting_and_aggregating_all_rows.
"""


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Now: totals = summarize([job for job in batch.jobs or []])
def schedule(batch, worker):
    totals = summarize([job for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Now: totals = summarize([DEFAULT for job in batch.jobs or []])
def schedule_2(batch, worker):
    totals = summarize([DEFAULT for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Now: totals = summarize([job.pop() for job in batch.jobs or []])
def schedule_3(batch, worker):
    totals = summarize([job.pop() for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Now: totals = summarize([(last := job.cost) for job in batch.jobs or []])
def schedule_4(batch, worker):
    totals = summarize([(last := job.cost) for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Now: totals = summarize([job.cost for job in catalog])
def schedule_5(batch, worker):
    totals = summarize([job.cost for job in catalog])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(queue for queue, load in worker.entries() if load >= 8)
def schedule_6(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in worker.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(queue for queue, load in totals.entries())
def schedule_7(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries())
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(queue for queue, load in totals.entries() if queue.active)
def schedule_8(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if queue.active)
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(queue for queue, load in totals.entries() if load >= batch.minimum)
def schedule_9(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= batch.minimum)
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(queue for queue, load in totals.entries() if load.pop())
def schedule_10(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load.pop())
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = sorted(load for queue, load in totals.entries() if load >= 8)
def schedule_11(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(load for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: queues = defer(queue for queue, load in totals.entries() if load >= 8)
def schedule_12(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = defer(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: def schedule(batch, worker):
# Now: def schedule(batch, worker, sorted):
def schedule_13(batch, worker, sorted):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues)


# Was: return worker.start(queues)
# Now: return worker.start(queues, totals)
def schedule_14(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    if not queues:
        return []
    return worker.start(queues, totals)


# Was: if not queues:
# Was: return []
# Was: return worker.start(queues)
# Now: return queues
def schedule_15(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    return queues
