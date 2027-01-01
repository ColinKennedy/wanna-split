"""An iteration variable inside a nested function is private to its generator."""


def prepare(item):
    label = _lines_5_7(item)
    def labels(entries):
        return set(item.name for item in entries)
    return render(label, labels)


# WS201
def _lines_5_7(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
