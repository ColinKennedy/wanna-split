"""An unrelated type test does not block an ordinary helper."""


def transform(parts):
    selected = test(parts)
    label = _lines_6_8(parts)
    return render(selected, label)


# WS201
def _lines_6_8(parts):
    raw = parts.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
