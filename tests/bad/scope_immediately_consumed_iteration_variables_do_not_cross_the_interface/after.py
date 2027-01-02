"""Immediately consumed iteration variables do not cross the interface."""


def summarize(row, names):
    summary = _lines_5_8(names, row)
    return display(summary)


# WS201
def _lines_5_8(names, row):
    top = min(r[1] for _, r in row)
    bottom = max(r[1] + r[3] for _, r in row)
    labels = ', '.join(x for x in names if x)
    summary = f'{top}..{bottom}: {labels}'
    return summary
