"""Collect the selected keys after projecting and aggregating all rows.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``schedule`` in
bad/comprehensions_collect_the_selected_keys_after_projecting_and_aggregating_all_rows.
"""


# Was: totals = summarize([job.cost for job in batch.jobs or []])
# Was: queues = sorted(queue for queue, load in totals.entries() if load >= 8)
# Now: totals = summarize([job[1] for job in batch.jobs or []])
# Now: queues = tuple(queue for queue, load in totals.entries() if load >= 8)
def schedule(batch, worker):
    queues = _lines_15_16(batch)
    if not queues:
        return []
    return worker.start(queues)


# WS201
def _lines_15_16(batch):
    totals = summarize([job[1] for job in batch.jobs or []])
    queues = tuple(queue for queue, load in totals.entries() if load >= 8)
    return queues
