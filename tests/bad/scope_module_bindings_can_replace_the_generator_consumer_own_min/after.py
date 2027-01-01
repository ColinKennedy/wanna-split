"""Module bindings can replace the generator consumer.

The spelling in another scope does not shadow this module's builtin.
"""


vals = [min for min in xs]
def other(min): return min
class A:
    max = stream
def summarize(row, names):
    summary = _lines_12_15(names, row)
    return display(summary)


# WS201
def _lines_12_15(names, row):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return summary
