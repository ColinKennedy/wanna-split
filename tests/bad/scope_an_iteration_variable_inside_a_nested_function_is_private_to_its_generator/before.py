"""An iteration variable inside a nested function is private to its generator."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def labels(entries):
        return set(item.name for item in entries)
    return render(label, labels)
