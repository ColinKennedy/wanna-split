"""Reject delayed reads writes and uncertain consumers.

``Was`` compares with ``summarize`` in
bad/scope_immediately_consumed_iteration_variables_do_not_cross_the_interface.
"""


# Was: top = min(r[1] for _, r in row)
# Now: top = min((last := r[1]) for _, r in row)
def summarize(row, names):
    top = min((last := r[1]) for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)
