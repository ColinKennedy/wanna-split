"""Leave the context manager and its contents in place."""


def prepare(item):
    with report():
        raw = item.name
        normalized = raw.strip()
        label = normalized.upper()
        return render(label)
