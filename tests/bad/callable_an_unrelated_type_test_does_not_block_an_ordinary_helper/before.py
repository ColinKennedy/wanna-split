"""An unrelated type test does not block an ordinary helper."""


def transform(parts):
    selected = test(parts)
    raw = parts.name
    normalized = raw.strip()
    label = normalized.upper()
    return render(selected, label)
