"""Immediately consumed iteration variables do not cross the interface."""


def summarize(row, names):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return display(summary)
