"""Definitions and the names they observe stay in the caller."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        return locals()
    return render(label, describe)
