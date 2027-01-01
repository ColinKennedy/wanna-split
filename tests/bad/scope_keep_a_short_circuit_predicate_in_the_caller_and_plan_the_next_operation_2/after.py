"""Keep a short circuit predicate in the caller and plan the next operation."""


def select(item, rules):
    if all(policy.matches(item, rule) for rule in rules):
        return None
    label = _lines_7_9(item)
    return display(label)


# WS201
def _lines_7_9(item):
    raw = item.name
    normalized = raw.strip()
    label = normalized.upper()
    return label
