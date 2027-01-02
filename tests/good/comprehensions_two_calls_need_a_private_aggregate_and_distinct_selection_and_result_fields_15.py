"""Two calls need a private aggregate and distinct selection and result fields.

A named stage can hide an eager intermediate list that has no binding.

``Was`` compares with ``schedule`` in
bad/comprehensions_collect_the_selected_keys_after_projecting_and_aggregating_all_rows.
"""


# Was: if not queues:
# Was: return []
# Was: return worker.start(queues)
# Now: return queues
def schedule(batch, worker):
    totals = summarize([job.cost for job in batch.jobs or []])
    queues = sorted(queue for queue, load in totals.entries() if load >= 8)
    return queues
