"""An iteration variable inside a nested function is private to its generator."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def labels(entries):
        return set(item.name for item in raw)
    return render(label, labels)


def prepare_2(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def labels(entries):
        return set(item.name + normalized for item in entries)
    return render(label, labels)


def prepare_3(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def labels(entries):
        return set(item.name for item in entries if normalized)
    return render(label, labels)


def prepare_4(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def labels(entries):
        return set(item.name for item in entries) or (normalized)
    return render(label, labels)
