"""Reject delayed reads writes and uncertain consumers.

``Was`` compares with ``summarize`` in
bad/scope_immediately_consumed_iteration_variables_do_not_cross_the_interface.
"""


# Was: top = min(r[1] for _, r in row)
# Now: top = min(r[1] + offset for _, r in row)
def summarize(row, names):
    top = min(r[1] + offset for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = min(r[1] for _, r in row if keep)
def summarize_2(row, names):
    top = min(r[1] for _, r in row if keep)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = min((last := r[1]) for _, r in row)
def summarize_3(row, names):
    top = min((last := r[1]) for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = min(x for _, r in row for x in r)
def summarize_4(row, names):
    top = min(x for _, r in row for x in r)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = min(r[1] async for _, r in row)
def summarize_5(row, names):
    top = min(r[1] async for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = collect(r[1] for _, r in row)
def summarize_6(row, names):
    top = collect(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = separator.join(x for x in row)
def summarize_7(row, names):
    top = separator.join(x for x in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: top = min(r[1] for _, r in row)
# Now: top = (r[1] for _, r in row)
def summarize_8(row, names):
    top = (r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Was: def summarize(row, names):
# Now: def summarize(row, names, min):
def summarize_9(row, names, min):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)


# Now: max = collect
def summarize_10(row, names):
    max = collect
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)
