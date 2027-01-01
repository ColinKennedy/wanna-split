"""Module bindings can replace the generator consumer.

The spelling in another scope does not shadow this module's builtin.

``Was`` compares with ``summarize`` in
bad/scope_immediately_consumed_iteration_variables_do_not_cross_the_interface.
"""


# Now: from helpers import stream as min
# Now: 
def summarize(row, names):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


from helpers import stream as min
