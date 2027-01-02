"""Definitions and the names they observe stay in the caller."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        nonlocal normalized
        normalized = None
    return render(label, describe)
