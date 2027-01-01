"""Definitions and the names they observe stay in the caller."""


def prepare(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        return normalized
    return render(label, describe)


def prepare_2(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        return locals()
    return render(label, describe)


def prepare_3(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        nonlocal normalized
        normalized = None
    return render(label, describe)


def prepare_4(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    def describe():
        def indirect():
            return normalized
        return indirect
    return render(label, describe)
